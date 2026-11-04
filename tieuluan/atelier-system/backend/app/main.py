import base64
import hashlib
import json
import os
import secrets
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from fastapi import FastAPI, Depends, Request, Response, HTTPException, UploadFile, File, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import select, func, delete
from sqlalchemy.exc import IntegrityError, OperationalError
from .config import settings
from .db import Base, engine, get_db, SessionLocal
from .models import *
from .schemas import *
from .security import current_user, require, fail, password_hash, verify_password, new_session, public_user, totp_counter, ROLES
from . import services as svc
from . import ai
from .adapters import verify_stripe, check_hmac
from .worker import run_once


@asynccontextmanager
async def lifespan(app):
    if settings.production and (settings.demo_seed or settings.payment_provider == 'mock' or not settings.cookie_secure):
        raise RuntimeError('Production requires DEMO_SEED=false, a real payment adapter and COOKIE_SECURE=true')
    if settings.auto_create_db:
        Base.metadata.create_all(engine)
    if settings.demo_seed:
        from .seed import seed
        with SessionLocal.begin() as db:
            seed(db)
    yield


app = FastAPI(title='Atelier Fashion API', version='4.0.0', lifespan=lifespan)
origins = [settings.frontend_url]
if not settings.production:
    origins += ['http://localhost:5173', 'http://127.0.0.1:5173', 'http://localhost:8080']
app.add_middleware(CORSMiddleware, allow_origins=list(set(origins)), allow_credentials=True,
                   allow_methods=['GET', 'POST', 'PUT', 'PATCH', 'DELETE'], allow_headers=['Content-Type', 'X-CSRF-Token'])


@app.middleware('http')
async def security_headers(request, call_next):
    if request.method not in ['GET', 'HEAD', 'OPTIONS'] and not request.url.path.startswith('/api/webhooks/'):
        origin = request.headers.get('origin')
        if origin and origin not in origins:
            return JSONResponse({'detail': 'Origin không được phép.'}, status_code=403)
    try:
        if int(request.headers.get('content-length', '0')) > 12*1024*1024:
            return JSONResponse({'detail': 'Tệp gửi lên quá lớn.'}, status_code=413)
    except ValueError:
        return JSONResponse({'detail': 'Content-Length không hợp lệ.'}, status_code=400)
    response = await call_next(request)
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['Cache-Control'] = 'no-store'
    return response


@app.exception_handler(IntegrityError)
async def conflict(request, error):
    return JSONResponse({'detail': 'Dữ liệu đã tồn tại hoặc xung đột với giao dịch khác. Hãy tải lại.'}, status_code=409)


@app.exception_handler(OperationalError)
async def unavailable(request, error):
    return JSONResponse({'detail': 'Giao dịch đang bận. Vui lòng thử lại với cùng mã yêu cầu.'}, status_code=503)


@app.get('/api/health')
def health():
    return {'status': 'ok', 'version': '2.0.0', 'payment_provider': settings.payment_provider,
            'demo': not settings.production, 'neural_ai': settings.ai_neural}


@app.post('/api/auth/register')
def register(data: Register, response: Response, db=Depends(get_db)):
    user = User(email=data.email.lower(), name=data.name, roles=['customer'], password_hash=password_hash(data.password))
    db.add(user); db.flush()
    session = new_session(db, user, response)
    return {'user': public_user(user), 'csrf': session.csrf}


@app.post('/api/auth/login')
def login(data: Login, request: Request, response: Response, db=Depends(get_db)):
    key = hashlib.sha256(f'{data.email.lower()}|{request.client.host}'.encode()).hexdigest()
    count = db.scalar(select(func.count()).select_from(LoginAttempt).where(LoginAttempt.key == key, LoginAttempt.created_at > now()-900))
    if count >= 10:
        fail(429, 'Đã thử đăng nhập nhiều lần. Vui lòng chờ 15 phút.')
    user = db.scalar(select(User).where(User.email == data.email.lower()).with_for_update())
    if not user or not user.active or not verify_password(data.password, user.password_hash):
        db.add(LoginAttempt(key=key)); db.commit()
        fail(401, 'Email hoặc mật khẩu không đúng.')
    mfa = False
    if user.totp_secret:
        counter = totp_counter(user.totp_secret, data.code)
        if counter is None or (user.last_totp_counter is not None and counter <= user.last_totp_counter):
            db.add(LoginAttempt(key=key)); db.commit()
            fail(401, 'Cần mã xác thực hai bước mới và hợp lệ.')
        user.last_totp_counter = counter
        mfa = True
    session = new_session(db, user, response, mfa)
    svc.audit(db, user, 'auth.login', user.id)
    return {'user': public_user(user), 'csrf': session.csrf}


@app.get('/api/auth/me')
def me(request: Request, user=Depends(current_user)):
    return {'user': public_user(user), 'csrf': request.state.session.csrf}


@app.post('/api/auth/logout')
def logout(request: Request, response: Response, user=Depends(current_user), db=Depends(get_db)):
    db.delete(request.state.session)
    response.delete_cookie('atelier_session', path='/')
    return {'ok': True}


@app.patch('/api/account')
def profile(data: Profile, user=Depends(current_user), db=Depends(get_db)):
    user.name = data.name
    return public_user(user)


@app.post('/api/account/mfa/setup')
def mfa_setup(user=Depends(current_user), db=Depends(get_db)):
    if user.totp_secret:
        fail(409, 'Xác thực hai bước đã bật.')
    user.pending_totp_secret = base64.b32encode(secrets.token_bytes(20)).decode()
    return {'secret': user.pending_totp_secret,
            'uri': f'otpauth://totp/Atelier:{user.email}?secret={user.pending_totp_secret}&issuer=Atelier'}


@app.post('/api/account/mfa/confirm')
def mfa_confirm(request: Request, code: str = Query(min_length=6, max_length=6), user=Depends(current_user), db=Depends(get_db)):
    counter = totp_counter(user.pending_totp_secret, code) if user.pending_totp_secret else None
    if counter is None:
        fail(422, 'Mã xác thực không đúng.')
    user.totp_secret, user.pending_totp_secret = user.pending_totp_secret, None
    user.last_totp_counter = counter
    request.state.session.mfa_verified = True
    svc.audit(db, user, 'account.mfa_enabled', user.id)
    return {'ok': True}


@app.get('/api/addresses')
def addresses(user=Depends(current_user), db=Depends(get_db)):
    return [svc.record(x) for x in db.scalars(select(Address).where(Address.user_id == user.id))]


@app.post('/api/addresses')
def add_address(data: AddressInput, user=Depends(current_user), db=Depends(get_db)):
    address = Address(user_id=user.id, **data.model_dump())
    db.add(address); db.flush()
    return svc.record(address)


@app.put('/api/addresses/{address_id}')
def edit_address(address_id: str, data: AddressInput, user=Depends(current_user), db=Depends(get_db)):
    address = db.get(Address, address_id)
    if not address or address.user_id != user.id:
        fail(404, 'Không tìm thấy địa chỉ.')
    for key, value in data.model_dump().items():
        setattr(address, key, value)
    return svc.record(address)


@app.delete('/api/addresses/{address_id}')
def remove_address(address_id: str, user=Depends(current_user), db=Depends(get_db)):
    address = db.get(Address, address_id)
    if not address or address.user_id != user.id:
        fail(404, 'Không tìm thấy địa chỉ.')
    db.delete(address)
    return {'ok': True}


@app.get('/api/categories')
def categories(db=Depends(get_db)):
    return [svc.record(x) for x in db.scalars(select(Category).order_by(Category.name))]


@app.get('/api/products')
def products(q: str = Query(default='', max_length=200), category: str = '', size: str = '', colour: str = '',
             min_price: int | None = Query(default=None, ge=0), max_price: int | None = Query(default=None, ge=0), db=Depends(get_db)):
    return svc.eligible_products(db, q, category, size, colour, min_price, max_price)


@app.get('/api/products/{slug}')
def product(slug: str, db=Depends(get_db)):
    item = db.scalar(select(Product).where(Product.slug == slug, Product.published.is_(True)))
    if not item:
        fail(404, 'Không tìm thấy sản phẩm.')
    return svc.product_record(db, item)


@app.get('/api/products/{product_id}/reviews')
def product_reviews(product_id: str, db=Depends(get_db)):
    return [{'id': x.id, 'rating': x.rating, 'text': x.text, 'created_at': x.created_at,
             'author': db.get(User, x.user_id).name} for x in db.scalars(select(Review).where(Review.product_id == product_id, Review.published.is_(True)))]


@app.get('/api/cart')
def cart(user=Depends(current_user), db=Depends(get_db)):
    return svc.cart_record(db, user)


@app.put('/api/cart')
def cart_update(data: CartInput, user=Depends(current_user), db=Depends(get_db)):
    return svc.update_cart(db, user, data)


@app.post('/api/checkout/quote')
def cart_quote(data: QuoteInput, user=Depends(current_user), db=Depends(get_db)):
    return svc.quote(db, user, data.address_id)


@app.post('/api/checkout')
def place_order(data: CheckoutInput, user=Depends(current_user), db=Depends(get_db)):
    return svc.checkout(db, user, data)


@app.get('/api/orders')
def orders(user=Depends(current_user), db=Depends(get_db)):
    return [svc.order_record(db, x) for x in db.scalars(select(Order).where(Order.user_id == user.id).order_by(Order.created_at.desc()))]


@app.get('/api/orders/{order_id}')
def order(order_id: str, user=Depends(current_user), db=Depends(get_db)):
    obj = svc.owned_order(db, user, order_id, ('warehouse', 'service', 'finance', 'manager'))
    svc.expire_order(db, obj)
    return svc.order_record(db, obj)


@app.post('/api/orders/{order_id}/cancel')
def cancel(order_id: str, user=Depends(current_user), db=Depends(get_db)):
    return svc.cancel_order(db, user, order_id)


@app.post('/api/orders/{order_id}/returns')
def returns(order_id: str, data: ReturnInput, user=Depends(current_user), db=Depends(get_db)):
    return svc.request_return(db, user, order_id, data)


@app.post('/api/returns/{return_id}/choice')
def remedy(return_id: str, data: RemedyInput, user=Depends(current_user), db=Depends(get_db)):
    request = svc.lock(db, ReturnRequest, return_id)
    svc.owned_order(db, user, request.order_id, ('service',))
    if request.status != 'AwaitingChoice':
        fail(409, 'Yêu cầu không chờ chọn phương án.')
    if data.remedy == 'withdraw':
        # Goods have already been received. Preserve allocated unit entitlement until staff resolves it.
        request.status = 'AwaitingChoice'
        request.decision = 'Khách rút lựa chọn đổi. CSKH cần giải quyết hàng đã nhận; không giải phóng quyền hoàn trùng.'
    else:
        request.remedy, request.status = 'refund', 'Inspected'
    svc.audit(db, user, 'return.choice', request.id, remedy=data.remedy)
    return svc.return_record(db, request)


@app.get('/api/notifications')
def notifications(user=Depends(current_user), db=Depends(get_db)):
    return [svc.record(x) for x in db.scalars(select(Notification).where(Notification.user_id == user.id).order_by(Notification.created_at.desc()).limit(100))]


@app.post('/api/notifications/{notification_id}/read')
def notice_read(notification_id: str, user=Depends(current_user), db=Depends(get_db)):
    row = db.get(Notification, notification_id)
    if not row or row.user_id != user.id:
        fail(404, 'Không tìm thấy thông báo.')
    row.read = True
    return {'ok': True}


@app.post('/api/reviews')
def review(data: ReviewInput, user=Depends(current_user), db=Depends(get_db)):
    order = svc.owned_order(db, user, data.order_id)
    if order.status != 'Delivered':
        fail(409, 'Chỉ đánh giá sản phẩm đã giao.')
    purchased = any(x.snapshot.get('product_id') == data.product_id for x in db.scalars(select(OrderLine).where(OrderLine.order_id == order.id)))
    if not purchased:
        fail(403, 'Sản phẩm không có trong đơn đã mua.')
    row = Review(user_id=user.id, **data.model_dump())
    db.add(row); db.flush()
    return svc.record(row)


@app.get('/api/ai/search')
def ai_search(q: str = Query(default='', max_length=500), method: Literal['hybrid', 'lexical', 'lsa', 'neural'] = 'hybrid',
              size: str = '', colour: str = '', category: str = '', min_price: int | None = Query(default=None, ge=0),
              max_price: int | None = Query(default=None, ge=0), db=Depends(get_db)):
    return ai.search(db, q, method, size=size, colour=colour, category=category, min_price=min_price, max_price=max_price)


@app.get('/api/ai/recommend/{product_id}')
def recommendations(product_id: str, size: str = '', colour: str = '', db=Depends(get_db)):
    return ai.recommend(db, product_id, size=size, colour=colour)


@app.post('/api/ai/image')
async def image_search(file: UploadFile = File(...), user=Depends(current_user), db=Depends(get_db)):
    return ai.image_search(db, await file.read(5*1024*1024+1))


@app.post('/api/ai/voice')
async def voice_search(file: UploadFile = File(...), user=Depends(current_user)):
    return ai.transcribe(await file.read(10*1024*1024+1))


@app.post('/api/ai/advice')
def advice(data: AskInput, user=Depends(current_user), db=Depends(get_db)):
    return ai.advice(db, data.question, data.product_id)


@app.post('/api/ai/feedback')
def feedback(data: FeedbackInput, user=Depends(current_user), db=Depends(get_db)):
    db.add(AIFeedback(user_id=user.id, **data.model_dump()))
    return {'ok': True}


@app.get('/api/policies')
def policies(db=Depends(get_db)):
    return [svc.record(x) for x in db.scalars(select(PolicyDocument).where(PolicyDocument.approved.is_(True)))]


STAFF = ('merchandiser', 'warehouse', 'service', 'finance', 'manager', 'admin')


@app.get('/api/staff/overview')
def overview(user=Depends(require(*STAFF)), db=Depends(get_db)):
    return {'orders': db.scalar(select(func.count()).select_from(Order)),
            'packing_queue': db.scalar(select(func.count()).select_from(Order).where(Order.status.in_(['Confirmed', 'Packing']))),
            'return_queue': db.scalar(select(func.count()).select_from(ReturnRequest).where(ReturnRequest.status.notin_(['Resolved', 'Rejected', 'Withdrawn']))),
            'exceptions': db.scalar(select(func.count()).select_from(InboxEvent).where(InboxEvent.status == 'Exception')),
            'roles': user.roles}


@app.get('/api/staff/products')
def staff_products(user=Depends(require('merchandiser')), db=Depends(get_db)):
    return [svc.product_record(db, p) for p in db.scalars(select(Product).order_by(Product.title))]


def save_product(db, actor, data, product_id=None):
    if not db.get(Category, data.category_id) or (data.size_chart_id and not db.get(SizeChart, data.size_chart_id)):
        fail(422, 'Danh mục hoặc bảng cỡ không hợp lệ.')
    if data.published and (not data.images or not any(v.active for v in data.variants)):
        fail(422, 'Cần ảnh và ít nhất một SKU hoạt động trước khi xuất bản.')
    if len({v.sku for v in data.variants}) != len(data.variants) or len({(v.size, v.colour) for v in data.variants}) != len(data.variants):
        fail(422, 'SKU hoặc tổ hợp size/màu bị trùng.')
    product = svc.lock(db, Product, product_id) if product_id else Product()
    for key, value in data.model_dump(exclude={'variants'}).items():
        setattr(product, key, value)
    if product_id:
        product.revision += 1
    db.add(product); db.flush()
    old = {v.sku: v for v in db.scalars(select(Variant).where(Variant.product_id == product.id))}
    for data_v in data.variants:
        variant = db.get(Variant, data_v.sku)
        if variant and variant.product_id != product.id:
            fail(409, 'SKU đã thuộc sản phẩm khác.')
        if not variant:
            variant = Variant(product_id=product.id, **data_v.model_dump())
            db.add(variant); db.flush()
            db.add(Inventory(sku=variant.sku))
        else:
            # SKU identity is stable once created; retire it instead of reinterpreting it.
            if variant.size != data_v.size or variant.colour != data_v.colour:
                fail(409, 'Không được thay đổi ý nghĩa size/màu của SKU đã tạo.')
            variant.price, variant.active = data_v.price, data_v.active
        old.pop(data_v.sku, None)
    for variant in old.values():
        variant.active = False
    svc.audit(db, actor, 'catalogue.saved', product.id, revision=product.revision)
    svc.enqueue(db, f'index:{product.id}:{product.revision}', 'index', product_id=product.id)
    db.flush()
    return svc.product_record(db, product)


@app.post('/api/staff/products')
def create_product(data: ProductInput, user=Depends(require('merchandiser')), db=Depends(get_db)):
    return save_product(db, user, data)


@app.put('/api/staff/products/{product_id}')
def edit_product(product_id: str, data: ProductInput, user=Depends(require('merchandiser')), db=Depends(get_db)):
    return save_product(db, user, data, product_id)


@app.get('/api/staff/size-charts')
def charts(user=Depends(require('merchandiser')), db=Depends(get_db)):
    return [svc.record(x) for x in db.scalars(select(SizeChart))]


class ChartInput(StrictInput):
    name: str = Field(min_length=2, max_length=120)
    version: int = Field(ge=1)
    measurements: list[dict[str, str]] = Field(min_length=1, max_length=20)


@app.post('/api/staff/size-charts')
def create_chart(data: ChartInput, user=Depends(require('merchandiser')), db=Depends(get_db)):
    # New immutable version; existing product snapshots retain the old chart id.
    row = SizeChart(**data.model_dump())
    db.add(row); db.flush()
    svc.audit(db, user, 'catalogue.chart_created', row.id)
    return svc.record(row)


class CategoryInput(StrictInput):
    name: str = Field(min_length=2, max_length=120)


@app.post('/api/staff/categories')
def create_category(data: CategoryInput, user=Depends(require('merchandiser')), db=Depends(get_db)):
    row = Category(name=data.name)
    db.add(row); db.flush()
    return svc.record(row)


@app.get('/api/staff/inventory')
def inventory(user=Depends(require('warehouse', 'manager')), db=Depends(get_db)):
    return [{**svc.record(stock), 'available': stock.on_hand-stock.reserved, 'title': product.title,
             'size': variant.size, 'colour': variant.colour}
            for stock, variant, product in db.execute(select(Inventory, Variant, Product).join(Variant, Inventory.sku == Variant.sku).join(Product, Variant.product_id == Product.id).order_by(Variant.sku))]


@app.post('/api/staff/inventory/movements')
def receive(data: StockInput, user=Depends(require('warehouse')), db=Depends(get_db)):
    return svc.stock_change(db, user, data)


@app.get('/api/staff/inventory/movements')
def movements(user=Depends(require('warehouse', 'manager')), db=Depends(get_db)):
    return [svc.record(x) for x in db.scalars(select(StockMovement).order_by(StockMovement.created_at.desc()).limit(200))]


@app.get('/api/staff/orders')
def staff_orders(user=Depends(require('warehouse', 'service', 'finance', 'manager')), db=Depends(get_db)):
    return [svc.order_record(db, x) for x in db.scalars(select(Order).order_by(Order.created_at.desc()).limit(200))]


@app.post('/api/staff/orders/{order_id}/transition')
def staff_transition(order_id: str, data: TransitionInput, user=Depends(require('warehouse', 'service')), db=Depends(get_db)):
    needed = 'service' if data.action == 'close_failure' else 'warehouse'
    if needed not in user.roles:
        fail(403, 'Vai trò không được thực hiện chuyển trạng thái này.')
    return svc.transition(db, user, order_id, data)


@app.get('/api/staff/returns')
def staff_returns(user=Depends(require('warehouse', 'service', 'finance')), db=Depends(get_db)):
    return [svc.return_record(db, x) for x in db.scalars(select(ReturnRequest).order_by(ReturnRequest.created_at.desc()))]


@app.post('/api/staff/returns/{return_id}/decision')
def return_decision(return_id: str, data: DecisionInput, user=Depends(require('service')), db=Depends(get_db)):
    return svc.decide_return(db, user, return_id, data)


@app.post('/api/staff/returns/{return_id}/inspect')
def return_inspect(return_id: str, data: InspectInput, user=Depends(require('warehouse')), db=Depends(get_db)):
    return svc.inspect_return(db, user, return_id, data)


class ExchangeDispatch(StrictInput):
    scans: dict[str, int]


@app.post('/api/staff/exchanges/{exchange_id}/dispatch')
def dispatch_exchange(exchange_id: str, data: ExchangeDispatch, user=Depends(require('warehouse')), db=Depends(get_db)):
    return svc.exchange_dispatch(db, user, exchange_id, data.scans)


@app.post('/api/staff/refunds')
def refund(data: RefundInput, user=Depends(require('finance')), db=Depends(get_db)):
    return svc.refund_return(db, user, data.return_id, data.request_key)


@app.get('/api/staff/finance')
def finance(user=Depends(require('finance')), db=Depends(get_db)):
    return {'payments': [svc.record(x) for x in db.scalars(select(Payment).order_by(Payment.created_at.desc()))],
            'refunds': [svc.record(x) for x in db.scalars(select(Refund).order_by(Refund.created_at.desc()))],
            'inbox': [svc.record(x) for x in db.scalars(select(InboxEvent).order_by(InboxEvent.created_at.desc()).limit(100))],
            'outbox': [svc.record(x) for x in db.scalars(select(Outbox).order_by(Outbox.created_at.desc()).limit(100))]}


@app.post('/api/staff/payments/{payment_id}/reconcile')
def reconcile(payment_id: str, user=Depends(require('finance')), db=Depends(get_db)):
    payment = svc.lock(db, Payment, payment_id)
    svc.enqueue(db, f'reconcile:{payment.id}:{now()//60}', 'reconcile', payment_id=payment.id)
    svc.audit(db, user, 'payment.reconcile_requested', payment.id)
    return {'queued': True}


@app.post('/api/staff/jobs/{kind}/{job_id}/retry')
def retry_job(kind: Literal['inbox', 'outbox'], job_id: str, user=Depends(require('finance')), db=Depends(get_db)):
    row = svc.lock(db, InboxEvent if kind == 'inbox' else Outbox, job_id)
    if row.status not in ['Exception', 'Retry']:
        fail(409, 'Tác vụ không ở trạng thái được thử lại.')
    row.status, row.next_retry = 'Pending', 0
    svc.audit(db, user, 'job.retry', job_id)
    return {'ok': True}


@app.get('/api/staff/reports')
def reports(start: str = '', end: str = '', user=Depends(require('manager', 'finance')), db=Depends(get_db)):
    zone = ZoneInfo('Asia/Bangkok')
    try:
        first = datetime.fromisoformat(start).replace(tzinfo=zone) if start else datetime.now(zone).replace(hour=0, minute=0, second=0, microsecond=0)-timedelta(days=30)
        last = datetime.fromisoformat(end).replace(tzinfo=zone)+timedelta(days=1) if end else datetime.now(zone)+timedelta(days=1)
    except ValueError:
        fail(422, 'Ngày báo cáo không hợp lệ.')
    if last <= first or (last-first).days > 366:
        fail(422, 'Chọn khoảng thời gian hợp lệ, tối đa 366 ngày.')
    a, b = int(first.timestamp()), int(last.timestamp())
    orders = db.scalars(select(Order).where(Order.created_at >= a, Order.created_at < b)).all()
    captures = db.scalars(select(Payment).where(Payment.status == 'Succeeded', Payment.captured_at >= a, Payment.captured_at < b)).all()
    refunds = db.scalars(select(Refund).where(Refund.status == 'Succeeded', Refund.completed_at >= a, Refund.completed_at < b)).all()
    captured, refunded = sum(x.amount for x in captures), sum(x.amount for x in refunds)
    days = {}
    for items, key, field in [(orders, 'order_value', 'created_at'), (captures, 'captured', 'captured_at'), (refunds, 'refunded', 'completed_at')]:
        for row in items:
            day = datetime.fromtimestamp(getattr(row, field), zone).date().isoformat()
            bucket = days.setdefault(day, {'date': day, 'order_value': 0, 'captured': 0, 'refunded': 0})
            bucket[key] += row.total if key == 'order_value' else row.amount
    sales = {}
    for line, order, shipment in db.execute(select(OrderLine, Order, Shipment).join(Order, OrderLine.order_id == Order.id).join(Shipment, Shipment.order_id == Order.id).where(Order.status.in_(['Shipped', 'Delivered', 'DeliveryFailed']))):
        movement = db.scalar(select(StockMovement).where(StockMovement.sku == line.sku, StockMovement.reference == f'dispatch:{order.id}'))
        if movement and a <= movement.created_at < b:
            sales[line.sku] = sales.get(line.sku, 0)+line.quantity
    return {'timezone': 'Asia/Bangkok', 'orders': len(orders), 'order_value': sum(x.total for x in orders),
            'captured': captured, 'refunded': refunded, 'net_cash': captured-refunded,
            'daily': sorted(days.values(), key=lambda x: x['date']), 'sku_units_dispatched': sales,
            'definition': 'Giá trị đơn theo ngày đặt; tiền thu/hoàn theo thời điểm xác thực. Dòng tiền ròng không phải lợi nhuận. SKU theo ngày xuất kho.'}


@app.get('/api/staff/users')
def users(user=Depends(require('admin')), db=Depends(get_db)):
    return [public_user(x) for x in db.scalars(select(User).order_by(User.created_at))]


@app.post('/api/staff/users')
def create_staff(data: StaffInput, user=Depends(require('admin')), db=Depends(get_db)):
    if not set(data.roles) <= ROLES or 'customer' in data.roles:
        fail(422, 'Vai trò nhân viên không hợp lệ.')
    row = User(email=data.email, name=data.name, roles=data.roles, password_hash=password_hash(data.password))
    db.add(row); db.flush()
    svc.audit(db, user, 'access.created', row.id, roles=data.roles)
    return public_user(row)


@app.patch('/api/staff/users/{user_id}')
def change_access(user_id: str, data: AccessInput, user=Depends(require('admin')), db=Depends(get_db)):
    row = svc.lock(db, User, user_id)
    if not set(data.roles) <= ROLES:
        fail(422, 'Vai trò không hợp lệ.')
    if row.id == user.id and (not data.active or 'admin' not in data.roles):
        fail(409, 'Không được tự khóa quyền quản trị đang sử dụng.')
    row.active, row.roles = data.active, data.roles
    db.execute(delete(SessionToken).where(SessionToken.user_id == row.id))
    svc.audit(db, user, 'access.changed', row.id, roles=data.roles, active=data.active)
    return public_user(row)


@app.get('/api/staff/audit')
def audit_log(user=Depends(require('admin', 'manager')), db=Depends(get_db)):
    return [svc.record(x) for x in db.scalars(select(AuditEvent).order_by(AuditEvent.created_at.desc()).limit(300))]


@app.get('/api/staff/reviews')
def moderation(user=Depends(require('merchandiser', 'service')), db=Depends(get_db)):
    return [svc.record(x) for x in db.scalars(select(Review).order_by(Review.created_at.desc()))]


@app.post('/api/staff/reviews/{review_id}/moderate')
def moderate(review_id: str, published: bool, user=Depends(require('merchandiser', 'service')), db=Depends(get_db)):
    row = svc.lock(db, Review, review_id)
    row.published = published
    svc.audit(db, user, 'review.moderated', row.id, published=published)
    return svc.record(row)


class PolicyInput(StrictInput):
    title: str = Field(min_length=3, max_length=160)
    content: str = Field(min_length=20, max_length=10000)
    version: int = Field(ge=1)
    approved: bool = False


@app.post('/api/staff/policies')
def policy(data: PolicyInput, user=Depends(require('service')), db=Depends(get_db)):
    row = PolicyDocument(**data.model_dump())
    db.add(row); db.flush()
    svc.audit(db, user, 'policy.created', row.id, version=row.version, approved=row.approved)
    return svc.record(row)


@app.post('/api/staff/shipments/{order_id}/receipt')
def carrier_receipt(order_id: str, data: CarrierReceiptInput, user=Depends(require('warehouse')), db=Depends(get_db)):
    order = svc.lock(db, Order, order_id)
    if order.status != 'DeliveryFailed':
        fail(409, 'Chỉ nhận hàng hoàn từ đơn đã đóng giao thất bại.')
    shipment = db.scalar(select(Shipment).where(Shipment.order_id == order.id))
    if not shipment or not db.scalar(select(TrackingEvent).where(TrackingEvent.shipment_id == shipment.id, TrackingEvent.status == 'ReturnedToSender')):
        fail(409, 'Cần bằng chứng hãng vận chuyển đã trả hàng.')
    if not data.quantities or set(data.damaged)-set(data.quantities):
        fail(422, 'Dữ liệu SKU nhận hàng không hợp lệ.')
    if not any(data.quantities.get(sku, 0)+data.damaged.get(sku, 0) > 0 for sku in data.quantities):
        fail(422, 'Cần ít nhất một đơn vị hàng thực nhận.')
    for sku in sorted(data.quantities):
        saleable, damaged = data.quantities[sku], data.damaged.get(sku, 0)
        if saleable < 0 or damaged < 0:
            fail(422, 'Số lượng kiểm hàng không hợp lệ.')
        if saleable+damaged == 0:
            continue
        line = db.scalar(select(OrderLine).where(OrderLine.order_id == order.id, OrderLine.sku == sku))
        if not line:
            fail(422, 'SKU không thuộc đơn đã xuất.')
        stock = svc.lock(db, Inventory, sku)
        reference = f'carrier-return:{order.id}:{data.receipt_ref}'
        existing = db.scalar(select(StockMovement).where(StockMovement.sku == sku, StockMovement.reference == reference))
        if existing:
            if existing.quantity != saleable or existing.damaged_quantity != damaged:
                fail(409, 'Mã nhận hàng đã được dùng với số lượng khác.')
            continue
        prior = db.scalars(select(StockMovement).where(StockMovement.sku == sku, StockMovement.reference.like(f'carrier-return:{order.id}:%'))).all()
        if sum(x.quantity+x.damaged_quantity for x in prior)+saleable+damaged > line.quantity:
            fail(409, 'Tổng nhận hoàn vượt số lượng đã xuất.')
        stock.on_hand += saleable
        stock.damaged += damaged
        db.add(StockMovement(sku=sku, quantity=saleable, damaged_quantity=damaged, reference=reference,
                             reason='Nhận hoàn từ vận chuyển', actor_id=user.id))
    svc.audit(db, user, 'shipment.return_received', order.id, receipt=data.receipt_ref)
    return {'ok': True}


@app.post('/api/webhooks/stripe')
async def stripe_webhook(request: Request, db=Depends(get_db)):
    raw = await request.body()
    try:
        event = verify_stripe(raw, request.headers.get('stripe-signature', ''))
    except (ValueError, KeyError):
        fail(400, 'Chữ ký webhook không hợp lệ.')
    obj = event['data']['object']
    event_type = event['type']
    if event_type in ['checkout.session.completed', 'checkout.session.async_payment_succeeded', 'checkout.session.async_payment_failed']:
        status = 'Succeeded' if obj.get('payment_status') == 'paid' else 'Failed' if event_type.endswith('failed') else 'Processing'
        payload = {'payment_id': obj.get('metadata', {}).get('payment_id'), 'provider_ref': obj['id'],
                   'amount': obj['amount_total'], 'currency': obj['currency'].upper(), 'status': status}
        provider = 'payment'
    elif event_type in ['refund.updated', 'refund.created', 'refund.failed']:
        payload = {'provider_ref': obj['id'], 'amount': obj['amount'], 'currency': obj['currency'].upper(),
                   'status': {'succeeded': 'Succeeded', 'failed': 'Failed', 'canceled': 'Failed'}.get(obj['status'], 'Pending')}
        provider = 'refund'
    else:
        return {'received': True, 'ignored': True}
    if not db.scalar(select(InboxEvent).where(InboxEvent.provider == provider, InboxEvent.event_id == event['id'])):
        db.add(InboxEvent(provider=provider, event_id=event['id'], payload=payload))
    return {'received': True}


@app.post('/api/webhooks/carrier')
async def carrier_webhook(request: Request, db=Depends(get_db)):
    raw = await request.body()
    if not check_hmac(raw, request.headers.get('X-Carrier-Signature', ''), settings.carrier_webhook_secret):
        fail(400, 'Chữ ký sự kiện vận chuyển không hợp lệ.')
    try:
        data = CarrierEventInput.model_validate_json(raw)
    except ValueError:
        fail(422, 'Sự kiện vận chuyển không hợp lệ.')
    if not db.scalar(select(InboxEvent).where(InboxEvent.provider == 'carrier', InboxEvent.event_id == data.event_id)):
        db.add(InboxEvent(provider='carrier', event_id=data.event_id, payload=data.model_dump()))
    return {'received': True}


def demo_only():
    if settings.production or settings.payment_provider != 'mock':
        fail(404, 'Không khả dụng trong môi trường này.')


@app.post('/api/demo/tick')
def demo_tick(user=Depends(current_user), db=Depends(get_db)):
    demo_only()
    db.commit()  # Release request transaction before the worker opens independent sessions.
    return run_once()


@app.post('/api/demo/orders/{order_id}/pay')
def demo_pay(order_id: str, user=Depends(current_user), db=Depends(get_db)):
    demo_only()
    order = svc.owned_order(db, user, order_id)
    payment = db.scalar(select(Payment).where(Payment.order_id == order.id).order_by(Payment.created_at))
    if not payment or not payment.provider_ref:
        fail(409, 'Chưa tạo xong phiên thanh toán. Hãy tải lại sau vài giây.')
    event_id = f'mock-capture:{payment.id}'
    if not db.scalar(select(InboxEvent).where(InboxEvent.provider == 'payment', InboxEvent.event_id == event_id)):
        db.add(InboxEvent(provider='payment', event_id=event_id, payload={'payment_id': payment.id, 'provider_ref': payment.provider_ref,
                                                                        'amount': payment.amount, 'currency': 'VND', 'status': 'Succeeded'}))
    return {'queued': True, 'demo': True}


@app.post('/api/demo/carrier')
def demo_carrier(data: CarrierEventInput, user=Depends(require('warehouse')), db=Depends(get_db)):
    demo_only()
    if not db.scalar(select(InboxEvent).where(InboxEvent.provider == 'carrier', InboxEvent.event_id == data.event_id)):
        db.add(InboxEvent(provider='carrier', event_id=data.event_id, payload=data.model_dump()))
    return {'queued': True, 'demo': True}
