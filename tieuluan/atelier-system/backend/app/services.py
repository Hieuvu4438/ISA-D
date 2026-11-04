"""Transactional business rules. No provider network calls while stock/order locks are held."""
import hashlib
import json
from sqlalchemy import select, func
from .models import *
from .security import fail

SHIPPING_VND = 30000
HOLD_SECONDS = 15 * 60
RETURN_SECONDS = 14 * 86400


def record(obj):
    return {c.name: getattr(obj, c.name) for c in obj.__table__.columns}


def lock(db, model, key):
    result = db.scalar(select(model).where(model.__table__.primary_key.columns.values()[0] == key).with_for_update())
    if not result:
        fail(404, 'Không tìm thấy dữ liệu yêu cầu.')
    return result


def audit(db, actor, action, reference, **detail):
    db.add(AuditEvent(actor_id=actor.id if actor else None, action=action, reference=reference, detail=detail))


def enqueue(db, key, kind, **payload):
    if not db.scalar(select(Outbox).where(Outbox.operation_key == key)):
        db.add(Outbox(operation_key=key, kind=kind, payload=payload))


def notify(db, order, key, message):
    enqueue(db, key, 'notify', user_id=order.user_id, message=message)


def owned_order(db, user, order_id, staff_roles=()):
    order = lock(db, Order, order_id)
    if order.user_id != user.id and not set(user.roles) & set(staff_roles):
        fail(404, 'Không tìm thấy đơn hàng.')
    return order


def variants_for(db, product_id):
    output = []
    for variant, stock in db.execute(select(Variant, Inventory).join(Inventory).where(Variant.product_id == product_id).order_by(Variant.sku)):
        output.append({**record(variant), 'available': stock.on_hand-stock.reserved})
    return output


def product_record(db, product):
    category = db.get(Category, product.category_id)
    chart = db.get(SizeChart, product.size_chart_id) if product.size_chart_id else None
    return {**record(product), 'category': category.name, 'variants': variants_for(db, product.id),
            'size_chart': record(chart) if chart else None}


def eligible_products(db, q='', category='', size='', colour='', min_price=None, max_price=None):
    products = db.scalars(select(Product).where(Product.published.is_(True)).order_by(Product.created_at.desc(), Product.id)).all()
    output = []
    for product in products:
        if category and product.category_id != category:
            continue
        if q and q.casefold() not in f'{product.title} {product.description} {product.material}'.casefold():
            continue
        item = product_record(db, product)
        matching = [v for v in item['variants'] if v['active']
                    and (not size or v['size'] == size) and (not colour or v['colour'] == colour)
                    and (min_price is None or v['price'] >= min_price)
                    and (max_price is None or v['price'] <= max_price)]
        if matching:
            item['matching_skus'] = [v['sku'] for v in matching]
            output.append(item)
    return output


def cart_record(db, user):
    lines = []
    for line in db.scalars(select(CartLine).where(CartLine.user_id == user.id).order_by(CartLine.sku)):
        variant = db.get(Variant, line.sku)
        product = db.get(Product, variant.product_id)
        stock = db.get(Inventory, variant.sku)
        lines.append({**record(line), 'variant': record(variant), 'product': record(product),
                      'available': stock.on_hand-stock.reserved})
    return {'revision': user.cart_revision, 'lines': lines}


def update_cart(db, user, data):
    user = lock(db, User, user.id)
    if user.cart_revision != data.revision:
        fail(409, 'Giỏ hàng đã thay đổi ở nơi khác. Hãy tải lại.')
    variant = db.get(Variant, data.sku)
    if not variant or not variant.active or not db.get(Product, variant.product_id).published:
        fail(409, 'Biến thể này không còn được bán.')
    line = db.scalar(select(CartLine).where(CartLine.user_id == user.id, CartLine.sku == data.sku))
    if data.quantity == 0:
        if line:
            db.delete(line)
    elif line:
        line.quantity = data.quantity
    else:
        db.add(CartLine(user_id=user.id, sku=data.sku, quantity=data.quantity))
    user.cart_revision += 1
    db.flush()
    return cart_record(db, user)


def quote(db, user, address_id):
    address = db.get(Address, address_id)
    if not address or address.user_id != user.id:
        fail(404, 'Không tìm thấy địa chỉ của bạn.')
    cart = cart_record(db, user)
    if not cart['lines']:
        fail(409, 'Giỏ hàng đang trống.')
    lines = []
    for row in cart['lines']:
        v, p = row['variant'], row['product']
        if not v['active'] or not p['published']:
            fail(409, 'Có sản phẩm ngừng bán trong giỏ hàng.')
        lines.append({'sku': v['sku'], 'quantity': row['quantity'], 'unit_price': v['price'], 'discount': 0,
                      'snapshot': {'title': p['title'], 'size': v['size'], 'colour': v['colour'],
                                   'image': p['images'][0] if p['images'] else None,
                                   'product_id': p['id'], 'size_chart_id': p['size_chart_id']}})
    total = sum(x['quantity']*x['unit_price']-x['discount'] for x in lines)
    delivery = 0 if total >= 1000000 else SHIPPING_VND
    payload = {'revision': cart['revision'], 'address': {k: getattr(address, k) for k in ['recipient', 'phone', 'line', 'city']},
               'lines': lines, 'shipping': delivery, 'total': total+delivery, 'currency': 'VND'}
    payload['quote_hash'] = hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    return payload


def checkout(db, user, data):
    user = lock(db, User, user.id)
    fingerprint = hashlib.sha256(json.dumps(data.model_dump(exclude={'request_key'}), sort_keys=True).encode()).hexdigest()
    old = db.scalar(select(Order).where(Order.user_id == user.id, Order.request_key == data.request_key))
    if old:
        if old.fingerprint != fingerprint:
            fail(409, 'Mã đặt hàng đã được dùng với nội dung khác.')
        return order_record(db, old)
    current = quote(db, user, data.address_id)
    if data.revision != current['revision'] or data.quote_hash != current['quote_hash']:
        fail(409, 'Giá, địa chỉ hoặc giỏ hàng đã thay đổi. Vui lòng xác nhận báo giá mới.')
    for line in current['lines']:
        stock = lock(db, Inventory, line['sku'])
        if stock.on_hand-stock.reserved < line['quantity']:
            fail(409, f"Không đủ tồn kho cho {line['sku']}. Chưa tạo đơn hoặc giữ hàng.")
    order = Order(user_id=user.id, request_key=data.request_key, fingerprint=fingerprint,
                  address=current['address'], total=current['total'], shipping=current['shipping'], expires_at=now()+HOLD_SECONDS)
    db.add(order)
    db.flush()
    for line in current['lines']:
        stock = db.get(Inventory, line['sku'])
        stock.reserved += line['quantity']
        db.add(OrderLine(order_id=order.id, **line))
        db.add(Reservation(order_id=order.id, sku=line['sku'], quantity=line['quantity'], operation=f'order:{order.id}'))
    payment = Payment(order_id=order.id, amount=order.total, operation_key=f'payment:{order.id}')
    db.add(payment)
    db.flush()
    enqueue(db, payment.operation_key, 'payment', payment_id=payment.id)
    for line in db.scalars(select(CartLine).where(CartLine.user_id == user.id)):
        db.delete(line)
    user.cart_revision += 1
    audit(db, user, 'order.created', order.id)
    db.flush()
    return order_record(db, order)


def order_record(db, order):
    lines = [record(x) for x in db.scalars(select(OrderLine).where(OrderLine.order_id == order.id))]
    payments = [record(x) for x in db.scalars(select(Payment).where(Payment.order_id == order.id))]
    shipment = db.scalar(select(Shipment).where(Shipment.order_id == order.id))
    payment_ids = [x['id'] for x in payments]
    refunds = [record(x) for x in db.scalars(select(Refund).where(Refund.payment_id.in_(payment_ids)))] if payment_ids else []
    requests = [return_record(db, r) for r in db.scalars(select(ReturnRequest).where(ReturnRequest.order_id == order.id))]
    return {**record(order), 'lines': lines, 'payments': payments, 'shipment': record(shipment) if shipment else None,
            'refunds': refunds, 'returns': requests}


def release(db, order):
    holds = db.scalars(select(Reservation).where(Reservation.order_id == order.id, Reservation.kind == 'purchase', Reservation.status == 'Active').order_by(Reservation.sku)).all()
    for hold in holds:
        stock = lock(db, Inventory, hold.sku)
        stock.reserved -= hold.quantity
        hold.status = 'Released'


def refund_commit(db, payment, key, amount, reason, request_id=None, allocations=()):
    payment = lock(db, Payment, payment.id)
    existing = db.scalar(select(Refund).where(Refund.operation_key == key))
    if existing:
        return existing
    committed = db.scalar(select(func.coalesce(func.sum(Refund.amount), 0)).where(Refund.payment_id == payment.id, Refund.status.in_(['Requested', 'Pending', 'Succeeded', 'Failed'])))
    if payment.status != 'Succeeded' or amount <= 0 or amount+committed > payment.amount:
        fail(409, 'Khoản hoàn vượt quá tiền đã thu hoặc đang được cam kết hoàn.')
    refund = Refund(payment_id=payment.id, operation_key=key, amount=amount, reason=reason, request_id=request_id)
    db.add(refund)
    db.flush()
    for line_id, ordinal, value in allocations:
        db.add(RefundAllocation(refund_id=refund.id, order_line_id=line_id, ordinal=ordinal, amount=value))
    enqueue(db, key, 'refund', refund_id=refund.id)
    return refund


def compensate(db, order, reason):
    for payment in db.scalars(select(Payment).where(Payment.order_id == order.id, Payment.status == 'Succeeded')):
        existing = db.scalar(select(func.coalesce(func.sum(Refund.amount), 0)).where(Refund.payment_id == payment.id))
        if existing < payment.amount:
            refund_commit(db, payment, f'compensate:{payment.id}', payment.amount-existing, reason)


def expire_order(db, order):
    if order.status == 'PendingPayment' and order.expires_at <= now():
        release(db, order)
        order.status = 'Expired'
        order.version += 1
        audit(db, None, 'order.expired', order.id)
        enqueue(db, f'cancel-payment:{order.id}', 'cancel_payment', order_id=order.id)
        compensate(db, order, 'Thanh toán sau hạn giữ hàng')


def cancel_order(db, user, order_id):
    order = owned_order(db, user, order_id, ('service',))
    expire_order(db, order)
    if order.status == 'Cancelled':
        return order_record(db, order)
    if order.status not in ['PendingPayment', 'Confirmed']:
        fail(409, 'Chỉ được hủy đơn trước khi bắt đầu đóng gói.')
    release(db, order)
    order.status = 'Cancelled'
    order.version += 1
    compensate(db, order, 'Hủy trước đóng gói, gồm phí giao hàng')
    enqueue(db, f'cancel-payment:{order.id}', 'cancel_payment', order_id=order.id)
    audit(db, user, 'order.cancelled', order.id)
    notify(db, order, f'notice:cancel:{order.id}', 'Đơn hàng đã hủy. Khoản hoàn tiền được theo dõi riêng.')
    db.flush()
    return order_record(db, order)


def apply_payment_event(db, event):
    payload = event.payload
    payment_id = payload.get('payment_id')
    payment = db.get(Payment, payment_id) if payment_id else db.scalar(select(Payment).where(Payment.provider_ref == payload.get('provider_ref')))
    if not payment or not payment.provider_ref or payment.provider_ref != payload.get('provider_ref'):
        raise ValueError('Unknown/mismatched payment reference')
    order = lock(db, Order, payment.order_id)
    payment = lock(db, Payment, payment.id)
    if payload.get('currency') != payment.currency or payload.get('amount') != payment.amount:
        raise ValueError('Amount/currency mismatch: manual reconciliation required')
    status = payload.get('status')
    if status == 'Succeeded':
        if payment.status == 'Succeeded':
            return
        expire_order(db, order)
        another = db.scalar(select(Payment).where(Payment.order_id == order.id, Payment.status == 'Succeeded', Payment.id != payment.id))
        payment.status = 'Succeeded'
        payment.captured_at = now()
        payment.error = None
        if order.status == 'PendingPayment' and not another:
            holds = db.scalars(select(Reservation).where(Reservation.order_id == order.id, Reservation.kind == 'purchase', Reservation.status == 'Active')).all()
            if not holds:
                raise ValueError('Missing active allocation')
            order.status = 'Confirmed'
            order.version += 1
            notify(db, order, f'notice:paid:{order.id}', 'Đã xác nhận thanh toán. Đơn hàng đang chờ đóng gói.')
        elif another or order.status in ['Expired', 'Cancelled', 'DeliveryFailed']:
            refund_commit(db, payment, f'compensate:{payment.id}', payment.amount, 'Thanh toán trễ hoặc thu thêm ngoài đơn đã được tài trợ')
    elif status in ['Failed', 'Cancelled'] and payment.status != 'Succeeded':
        payment.status = status
    elif status == 'Processing' and payment.status not in ['Succeeded', 'Cancelled']:
        payment.status = status
    audit(db, None, 'payment.event', payment.id, event_id=event.event_id, status=status)


def stock_change(db, user, data):
    stock = lock(db, Inventory, data.sku)
    prior = db.scalar(select(StockMovement).where(StockMovement.sku == data.sku, StockMovement.reference == data.reference))
    if prior:
        if prior.quantity != data.quantity or prior.damaged_quantity != data.damaged or prior.reason != data.reason:
            fail(409, 'Mã phiếu kho đã được sử dụng với nội dung khác.')
        return record(prior)
    if stock.on_hand+data.quantity < stock.reserved:
        fail(409, 'Điều chỉnh không được làm tồn khả dụng âm.')
    stock.on_hand += data.quantity
    stock.damaged += data.damaged
    movement = StockMovement(sku=data.sku, quantity=data.quantity, damaged_quantity=data.damaged,
                             reference=data.reference, reason=data.reason, actor_id=user.id)
    db.add(movement)
    audit(db, user, 'stock.adjust', data.sku, quantity=data.quantity, movement_reference=data.reference)
    db.flush()
    return record(movement)


def transition(db, user, order_id, data):
    order = lock(db, Order, order_id)
    if order.version != data.version:
        fail(409, 'Đơn hàng đã đổi trạng thái. Hãy tải lại trước khi thao tác.')
    if data.action == 'pack':
        if order.status != 'Confirmed' or not db.scalar(select(Payment).where(Payment.order_id == order.id, Payment.status == 'Succeeded')):
            fail(409, 'Chỉ đóng gói đơn đã xác nhận tiền và tồn kho.')
        order.status = 'Packing'
    elif data.action == 'dispatch':
        if order.status != 'Packing':
            fail(409, 'Đơn hàng chưa sẵn sàng xuất kho.')
        lines = db.scalars(select(OrderLine).where(OrderLine.order_id == order.id)).all()
        if data.scans != {x.sku: x.quantity for x in lines}:
            fail(409, 'SKU hoặc số lượng kiểm hàng không khớp phiếu lấy hàng.')
        # Carrier registration is performed by the worker before final stock dispatch.
        shipment = db.scalar(select(Shipment).where(Shipment.order_id == order.id))
        if not shipment:
            enqueue(db, f'shipment:{order.id}', 'shipment', order_id=order.id)
            return {'pending_registration': True, 'message': 'Đang tạo vận đơn. Vui lòng thử xuất kho sau khi có mã vận đơn.'}
        holds = db.scalars(select(Reservation).where(Reservation.order_id == order.id, Reservation.kind == 'purchase', Reservation.status == 'Active').order_by(Reservation.sku)).all()
        if {h.sku: h.quantity for h in holds} != data.scans:
            fail(409, 'Không đủ phân bổ kho đang hoạt động.')
        for hold in holds:
            stock = lock(db, Inventory, hold.sku)
            stock.reserved -= hold.quantity
            stock.on_hand -= hold.quantity
            hold.status = 'Consumed'
            db.add(StockMovement(sku=hold.sku, quantity=-hold.quantity, reference=f'dispatch:{order.id}', reason='Xuất giao hàng', actor_id=user.id))
        shipment.status = 'InTransit'
        order.status = 'Shipped'
        notify(db, order, f'notice:shipped:{order.id}', f'Đơn đã xuất kho. Vận đơn {shipment.tracking_ref}.')
    else:
        if order.status != 'Shipped' or len(data.evidence) < 10:
            fail(409, 'Cần đơn đang giao và bằng chứng giao thất bại vĩnh viễn.')
        shipment = db.scalar(select(Shipment).where(Shipment.order_id == order.id))
        evidence = db.scalar(select(TrackingEvent).where(TrackingEvent.shipment_id == shipment.id, TrackingEvent.status.in_(['DeliveryFailed', 'ReturnedToSender'])))
        if not evidence:
            fail(409, 'Chưa có sự kiện giao thất bại đã xác thực từ đơn vị vận chuyển.')
        order.status = 'DeliveryFailed'
        compensate(db, order, 'Giao thất bại vĩnh viễn, hoàn cả phí giao hàng')
    order.version += 1
    audit(db, user, f'order.{data.action}', order.id, evidence=data.evidence)
    db.flush()
    return order_record(db, order)


def apply_carrier_event(db, data):
    shipment = db.scalar(select(Shipment).where(Shipment.tracking_ref == data['tracking_ref']))
    if not shipment:
        raise ValueError('Unknown tracking reference')
    order = lock(db, Order, shipment.order_id)
    old = db.scalar(select(TrackingEvent).where(TrackingEvent.event_id == data['event_id']))
    if old:
        return
    if data['occurred_at'] > now()+300 or data['occurred_at'] < order.created_at:
        raise ValueError('Invalid carrier event time')
    db.add(TrackingEvent(shipment_id=shipment.id, event_id=data['event_id'], status=data['status'], occurred_at=data['occurred_at']))
    if order.status == 'Shipped':
        if data['status'] == 'Delivered':
            order.status = 'Delivered'
            order.delivered_at = data['occurred_at']
            order.version += 1
            shipment.status = 'Delivered'
            notify(db, order, f'notice:delivered:{order.id}', 'Đơn đã giao. Bạn có thể yêu cầu đổi trả trong 14 ngày.')
        elif shipment.status != 'Delivered':
            latest = db.scalar(select(func.max(TrackingEvent.occurred_at)).where(TrackingEvent.shipment_id == shipment.id))
            if latest is None or data['occurred_at'] >= latest:
                shipment.status = data['status']
    audit(db, None, 'shipment.event', shipment.id, event_id=data['event_id'], status=data['status'])


def return_record(db, request):
    lines = []
    for line in db.scalars(select(ReturnLine).where(ReturnLine.request_id == request.id)):
        exchange = db.scalar(select(Exchange).where(Exchange.return_line_id == line.id))
        lines.append({**record(line), 'exchange': record(exchange) if exchange else None})
    return {**record(request), 'lines': lines}


def request_return(db, user, order_id, data):
    order = owned_order(db, user, order_id)
    old = db.scalar(select(ReturnRequest).where(ReturnRequest.order_id == order.id, ReturnRequest.request_key == data.request_key))
    if old:
        existing = sorted((x.order_line_id, x.quantity, x.replacement_sku or '') for x in db.scalars(select(ReturnLine).where(ReturnLine.request_id == old.id)))
        supplied = sorted((x.order_line_id, x.quantity, x.replacement_sku or '') for x in data.lines)
        if old.reason != data.reason or old.remedy != data.remedy or existing != supplied:
            fail(409, 'Mã yêu cầu đổi trả đã được dùng với nội dung khác.')
        return return_record(db, old)
    if order.status != 'Delivered' or not order.delivered_at or now() > order.delivered_at+RETURN_SECONDS:
        fail(409, 'Đơn chưa giao hoặc đã quá thời hạn yêu cầu đổi trả 14 ngày.')
    if len({x.order_line_id for x in data.lines}) != len(data.lines):
        fail(422, 'Mỗi dòng đơn chỉ được xuất hiện một lần.')
    request = ReturnRequest(order_id=order.id, request_key=data.request_key, reason=data.reason, remedy=data.remedy)
    db.add(request)
    db.flush()
    for item in sorted(data.lines, key=lambda x: x.order_line_id):
        line = lock(db, OrderLine, item.order_line_id)
        if line.order_id != order.id:
            fail(404, 'Dòng sản phẩm không thuộc đơn hàng.')
        others = db.execute(select(ReturnLine, ReturnRequest.status).join(ReturnRequest).where(ReturnLine.order_line_id == line.id)).all()
        used = {n for r, status in others if status not in ['Rejected', 'Withdrawn'] for n in r.ordinals}
        remaining = [n for n in range(line.quantity) if n not in used]
        if len(remaining) < item.quantity:
            fail(409, 'Số lượng yêu cầu vượt quá phần còn được đổi trả.')
        if data.remedy == 'exchange':
            target = db.get(Variant, item.replacement_sku)
            original = db.get(Variant, line.sku)
            if not target or not target.active or target.product_id != original.product_id or target.price != line.unit_price or target.sku == line.sku:
                fail(409, 'Chỉ đổi sang size/màu khác cùng sản phẩm và giá đã mua.')
        db.add(ReturnLine(request_id=request.id, order_line_id=line.id, quantity=item.quantity,
                          replacement_sku=item.replacement_sku, ordinals=remaining[:item.quantity]))
    audit(db, user, 'return.requested', request.id)
    db.flush()
    return return_record(db, request)


def decide_return(db, actor, request_id, data):
    request = lock(db, ReturnRequest, request_id)
    if request.status != 'Requested':
        fail(409, 'Yêu cầu đã được xử lý.')
    request.status = 'Approved' if data.approved else 'Rejected'
    request.decision = data.reason
    order = db.get(Order, request.order_id)
    notify(db, order, f'notice:decision:{request.id}', f'Yêu cầu đổi trả: {request.status}. {data.reason}')
    audit(db, actor, 'return.decision', request.id, approved=data.approved, reason=data.reason)
    db.flush()
    return return_record(db, request)


def inspect_return(db, actor, request_id, data):
    request = lock(db, ReturnRequest, request_id)
    line = lock(db, ReturnLine, data.return_line_id)
    if line.request_id != request.id:
        fail(404, 'Dòng nhận hàng không thuộc yêu cầu.')
    old = db.scalar(select(Inspection).where(Inspection.return_line_id == line.id, Inspection.receipt_ref == data.receipt_ref))
    if old:
        if (old.received, old.accepted, old.saleable) != (data.received, data.accepted, data.saleable):
            fail(409, 'Mã biên nhận đã được sử dụng với số lượng khác.')
        return return_record(db, request)
    if request.status not in ['Approved', 'Received']:
        fail(409, 'Yêu cầu chưa được duyệt hoặc đã kiểm đủ hàng.')
    if not 0 <= data.saleable <= data.accepted <= data.received or line.received+data.received > line.quantity:
        fail(409, 'Số lượng nhận, chấp nhận và bán lại không hợp lệ.')
    original = db.get(OrderLine, line.order_line_id)
    stock = lock(db, Inventory, original.sku)
    stock.on_hand += data.saleable
    stock.damaged += data.received-data.saleable
    line.received += data.received
    line.accepted += data.accepted
    line.saleable += data.saleable
    db.add(Inspection(return_line_id=line.id, receipt_ref=data.receipt_ref, received=data.received, accepted=data.accepted, saleable=data.saleable))
    db.add(StockMovement(sku=original.sku, quantity=data.saleable, damaged_quantity=data.received-data.saleable,
                         reference=f'return:{line.id}:{data.receipt_ref}', reason='Kiểm hàng hoàn', actor_id=actor.id))
    db.flush()
    all_lines = db.scalars(select(ReturnLine).where(ReturnLine.request_id == request.id)).all()
    if all(x.received == x.quantity for x in all_lines):
        request.status = 'Inspected'
        if not any(x.accepted for x in all_lines):
            request.status = 'Rejected'
            request.decision = 'Không có đơn vị nào được chấp nhận sau kiểm hàng.'
        elif request.remedy == 'exchange':
            allocate_exchange(db, request)
    else:
        request.status = 'Received'
    audit(db, actor, 'return.inspected', request.id, receipt=data.receipt_ref)
    db.flush()
    return return_record(db, request)


def allocate_exchange(db, request):
    lines = db.scalars(select(ReturnLine).where(ReturnLine.request_id == request.id)).all()
    # Aggregate repeated replacement SKUs before allocation; all replacements or none.
    needed = {}
    for line in lines:
        if line.accepted:
            needed[line.replacement_sku] = needed.get(line.replacement_sku, 0)+line.accepted
    for sku, quantity in sorted(needed.items()):
        stock = lock(db, Inventory, sku)
        variant = db.get(Variant, sku)
        if stock.on_hand-stock.reserved < quantity or not variant.active or not db.get(Product, variant.product_id).published:
            request.status = 'AwaitingChoice'
            return
    for line in lines:
        if not line.accepted:
            continue
        exchange = Exchange(return_line_id=line.id, sku=line.replacement_sku, quantity=line.accepted)
        db.add(exchange)
        db.flush()
        stock = db.get(Inventory, exchange.sku)
        stock.reserved += exchange.quantity
        db.add(Reservation(order_id=request.order_id, sku=exchange.sku, quantity=exchange.quantity,
                           kind='exchange', operation=f'exchange:{exchange.id}'))
    request.status = 'Inspected'


def exchange_dispatch(db, actor, exchange_id, scans):
    exchange = lock(db, Exchange, exchange_id)
    line = db.get(ReturnLine, exchange.return_line_id)
    request = lock(db, ReturnRequest, line.request_id)
    if exchange.status == 'Shipped':
        return record(exchange)
    if exchange.status != 'Allocated' or scans != {exchange.sku: exchange.quantity}:
        fail(409, 'Kiểm SKU/số lượng hàng đổi chưa đúng.')
    if not exchange.tracking_ref:
        enqueue(db, f'exchange-shipment:{exchange.id}', 'exchange_shipment', exchange_id=exchange.id)
        return {'pending_registration': True, 'message': 'Đang tạo vận đơn hàng đổi; xuất kho sau khi có mã vận đơn.'}
    hold = db.scalar(select(Reservation).where(Reservation.operation == f'exchange:{exchange.id}', Reservation.status == 'Active').with_for_update())
    if not hold:
        fail(409, 'Không có phân bổ kho cho hàng đổi.')
    stock = lock(db, Inventory, exchange.sku)
    stock.reserved -= exchange.quantity
    stock.on_hand -= exchange.quantity
    hold.status = 'Consumed'
    exchange.status = 'Shipped'
    db.add(StockMovement(sku=exchange.sku, quantity=-exchange.quantity, reference=f'exchange:{exchange.id}', reason='Xuất hàng đổi', actor_id=actor.id))
    db.flush()
    exchanges = db.scalars(select(Exchange).join(ReturnLine).where(ReturnLine.request_id == request.id)).all()
    if all(x.status == 'Shipped' for x in exchanges):
        request.status = 'Resolved'
    audit(db, actor, 'exchange.dispatched', exchange.id)
    return record(exchange)


def unit_net(line, ordinal):
    quotient, remainder = divmod(line.discount, line.quantity)
    return line.unit_price-quotient-(1 if ordinal < remainder else 0)


def refund_return(db, actor, request_id, key):
    request = lock(db, ReturnRequest, request_id)
    order = lock(db, Order, request.order_id)
    old = db.scalar(select(Refund).where(Refund.request_id == request.id))
    if old:
        return record(old)
    if request.status != 'Inspected' or request.remedy != 'refund':
        fail(409, 'Chỉ hoàn tiền sau kiểm hàng với phương án hoàn tiền.')
    allocations = []
    for returned in db.scalars(select(ReturnLine).where(ReturnLine.request_id == request.id).order_by(ReturnLine.order_line_id)):
        line = lock(db, OrderLine, returned.order_line_id)
        for ordinal in returned.ordinals[:returned.accepted]:
            if db.scalar(select(RefundAllocation).where(RefundAllocation.order_line_id == line.id, RefundAllocation.ordinal == ordinal)):
                fail(409, 'Đơn vị hàng này đã có cam kết hoàn tiền.')
            allocations.append((line.id, ordinal, unit_net(line, ordinal)))
    payment = db.scalar(select(Payment).where(Payment.order_id == order.id, Payment.status == 'Succeeded').order_by(Payment.captured_at))
    if not payment:
        fail(409, 'Chưa có thanh toán được xác thực.')
    refund = refund_commit(db, payment, f'return-refund:{request.id}:{key}', sum(x[2] for x in allocations),
                           'Hoàn giá trị hàng được chấp nhận sau kiểm hàng', request.id, allocations)
    audit(db, actor, 'refund.requested', refund.id, amount=refund.amount)
    db.flush()
    return record(refund)
