import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from fastapi.testclient import TestClient
from sqlalchemy import select, func
from app.models import *
from app.services import unit_net
from app.security import password_hash
from app.main import app
from conftest import prepare_order, place, paid, delivered


def test_catalogue_exact_variant_filters(system):
    c = system['client']()
    products = c.get('/api/products?size=M&colour=Ngà&max_price=450000').json()
    assert products
    for p in products:
        assert any(v['size'] == 'M' and v['colour'] == 'Ngà' and v['price'] <= 450000 and v['active'] for v in p['variants'])
    assert c.get('/api/products?size=XXL').json() == []


def test_cart_does_not_reserve_and_stale_revision(system):
    c = system['client']()
    _, sku, _ = prepare_order(c, 2)
    with system['factory']() as db:
        assert db.get(Inventory, sku).reserved == 0
        assert db.scalar(select(func.count()).select_from(Reservation)) == 0
    assert c.put('/api/cart', json={'sku': sku, 'quantity': 3, 'revision': 0}).status_code == 409


def test_checkout_idempotence_and_snapshot(system):
    c = system['client']()
    payload, sku, _ = prepare_order(c, 2)
    first = c.post('/api/checkout', json=payload)
    second = c.post('/api/checkout', json=payload)
    assert first.status_code == second.status_code == 200
    assert first.json()['id'] == second.json()['id']
    with system['factory'].begin() as db:
        db.get(Variant, sku).price += 100000
    current = c.get('/api/orders/'+first.json()['id']).json()
    assert current['lines'][0]['unit_price'] == 449000
    assert c.post('/api/checkout', json={**payload, 'quote_hash': 'changed'}).status_code == 409


def test_changed_quote_requires_new_consent(system):
    c = system['client']()
    payload, sku, _ = prepare_order(c)
    with system['factory'].begin() as db:
        db.get(Variant, sku).price += 1
    assert c.post('/api/checkout', json=payload).status_code == 409
    with system['factory']() as db:
        assert db.scalar(select(func.count()).select_from(Order)) == 0


def test_multiline_shortage_rolls_back_all(system):
    c = system['client']()
    payload, sku, p = prepare_order(c)
    second = next(v for v in p['variants'] if v['available'] == 0)
    revision = c.get('/api/cart').json()['revision']
    assert c.put('/api/cart', json={'sku': second['sku'], 'quantity': 1, 'revision': revision}).status_code == 200
    quote = c.post('/api/checkout/quote', json={'address_id': payload['address_id']}).json()
    payload.update(quote_hash=quote['quote_hash'], revision=quote['revision'])
    assert c.post('/api/checkout', json=payload).status_code == 409
    with system['factory']() as db:
        assert db.get(Inventory, sku).reserved == 0
        assert db.scalar(select(func.count()).select_from(Order)) == 0


def test_last_unit_concurrent_checkout(system):
    from app.schemas import CheckoutInput
    from app.services import checkout
    from fastapi import HTTPException
    c = system['client']()
    payload, sku, _ = prepare_order(c)
    with system['factory'].begin() as db:
        db.get(Inventory, sku).on_hand = 1
        original = db.scalar(select(User).where(User.email == 'customer@atelier.local'))
        other = User(email='second@example.test', name='Second customer', roles=['customer'], password_hash=password_hash('Password12345!'))
        db.add(other); db.flush()
        db.add(Address(user_id=other.id, recipient='Second customer', phone='0901111111', line='123 Demo Street', city='Hà Nội'))
        db.add(CartLine(user_id=other.id, sku=sku, quantity=1))
        ids = [original.id, other.id]
    from app.services import quote
    payloads = []
    for user_id in ids:
        with system['factory']() as db:
            user = db.get(User, user_id)
            address = db.scalar(select(Address).where(Address.user_id == user_id))
            q = quote(db, user, address.id)
            payloads.append(CheckoutInput(address_id=address.id, quote_hash=q['quote_hash'], revision=q['revision'], request_key='concurrency-key-01'))
    def attempt(pair):
        user_id, data = pair
        try:
            with system['factory'].begin() as db:
                checkout(db, db.get(User, user_id), data)
            return 'ok'
        except HTTPException as exc:
            return exc.status_code
    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(attempt, zip(ids, payloads)))
    assert sorted(outcomes, key=str) == [409, 'ok']
    with system['factory']() as db:
        assert db.get(Inventory, sku).reserved == 1


def test_payment_duplicate_events_and_cancel_refund(system):
    c, order, sku, _ = paid(system)
    with system['factory'].begin() as db:
        event = db.scalar(select(InboxEvent).where(InboxEvent.provider == 'payment'))
        db.add(InboxEvent(provider='payment', event_id='different-id-same-payment', payload=event.payload))
    system['tick']()
    assert c.post(f'/api/orders/{order["id"]}/cancel').status_code == 200
    system['tick']()
    with system['factory']() as db:
        assert db.get(Inventory, sku).reserved == 0
        refunds = db.scalars(select(Refund)).all()
        assert len(refunds) == 1 and refunds[0].amount == order['total']
        assert refunds[0].status == 'Succeeded'


def test_late_capture_expires_even_before_expiry_worker(system):
    c = system['client']()
    order, sku, _ = place(c)
    system['tick']()  # Create provider reference before advancing the deadline.
    with system['factory'].begin() as db:
        db.get(Order, order['id']).expires_at = now()-1
    assert c.post(f'/api/demo/orders/{order["id"]}/pay').status_code == 200
    from app.worker import process_inbox
    process_inbox(system['factory'], 10)  # No expiry sweep; callback must enforce deadline itself.
    with system['factory']() as db:
        assert db.get(Order, order['id']).status == 'Expired'
        assert db.get(Inventory, sku).reserved == 0
        assert db.scalar(select(Refund)).amount == order['total']


def test_wrong_amount_enters_exception_without_confirmation(system):
    c = system['client']()
    order, _, _ = place(c)
    system['tick']()
    with system['factory'].begin() as db:
        payment = db.scalar(select(Payment))
        db.add(InboxEvent(provider='payment', event_id='wrong-amount', payload={'payment_id': payment.id, 'provider_ref': payment.provider_ref,
                                                                              'amount': payment.amount-1, 'currency': 'VND', 'status': 'Succeeded'}))
    system['tick']()
    with system['factory']() as db:
        assert db.get(Order, order['id']).status == 'PendingPayment'
        assert db.scalar(select(InboxEvent)).status == 'Exception'


def test_packing_prevents_cancel_and_wrong_sku_dispatch(system):
    c, order, sku, _ = paid(system)
    w = system['client']('warehouse')
    response = w.post(f'/api/staff/orders/{order["id"]}/transition', json={'action': 'pack', 'version': order['version']})
    assert response.status_code == 200
    assert c.post(f'/api/orders/{order["id"]}/cancel').status_code == 409
    order = response.json()
    assert w.post(f'/api/staff/orders/{order["id"]}/transition', json={'action': 'dispatch', 'version': order['version'], 'scans': {'wrong-sku': 1}}).status_code == 409


def test_delivered_return_inspection_refund_and_review(system):
    c, order, sku, product = delivered(system, 2)
    with system['factory']() as db:
        before = db.get(Inventory, sku).on_hand
    line = order['lines'][0]
    data = {'request_key': 'return-test-0001', 'reason': 'Cần đổi cỡ sau khi thử', 'remedy': 'refund', 'lines': [{'order_line_id': line['id'], 'quantity': 2}]}
    response = c.post(f'/api/orders/{order["id"]}/returns', json=data)
    assert response.status_code == 200, response.text
    request = response.json()
    assert c.post(f'/api/orders/{order["id"]}/returns', json={**data, 'request_key': 'return-test-0002'}).status_code == 409
    service = system['client']('service')
    assert service.post(f'/api/staff/returns/{request["id"]}/decision', json={'approved': True, 'reason': 'Đủ điều kiện nhận hàng'}).status_code == 200
    warehouse = system['client']('warehouse')
    inspection = {'return_line_id': request['lines'][0]['id'], 'receipt_ref': 'receipt-test-0001', 'received': 2, 'accepted': 2, 'saleable': 1}
    assert warehouse.post(f'/api/staff/returns/{request["id"]}/inspect', json=inspection).status_code == 200
    assert warehouse.post(f'/api/staff/returns/{request["id"]}/inspect', json=inspection).status_code == 200
    with system['factory']() as db:
        stock = db.get(Inventory, sku)
        assert stock.on_hand == before+1 and stock.damaged == 1
    finance = system['client']('finance')
    refund = finance.post('/api/staff/refunds', json={'return_id': request['id'], 'request_key': 'refund-test-0001'})
    assert refund.status_code == 200, refund.text
    assert refund.json()['amount'] == 2*line['unit_price']
    assert finance.post('/api/staff/refunds', json={'return_id': request['id'], 'request_key': 'refund-test-0002'}).json()['id'] == refund.json()['id']
    system['tick'](); system['tick']()
    final = c.get(f'/api/orders/{order["id"]}').json()
    assert final['status'] == 'Delivered' and final['returns'][0]['status'] == 'Resolved'
    assert c.post('/api/reviews', json={'order_id': order['id'], 'product_id': product['id'], 'rating': 5, 'text': 'Chất liệu tốt, mặc thoải mái.'}).status_code == 200
    assert c.get(f'/api/products/{product["id"]}/reviews').json() == []
    reviews = service.get('/api/staff/reviews').json()
    assert service.post(f'/api/staff/reviews/{reviews[0]["id"]}/moderate?published=true').status_code == 200
    assert len(c.get(f'/api/products/{product["id"]}/reviews').json()) == 1


def test_exchange_allocation_and_dispatch(system):
    c, order, sku, product = delivered(system)
    target = next(v for v in product['variants'] if v['sku'] != sku and v['available'] > 0)
    response = c.post(f'/api/orders/{order["id"]}/returns', json={'request_key': 'exchange-test-01', 'reason': 'Đổi sang cỡ khác', 'remedy': 'exchange',
                                                              'lines': [{'order_line_id': order['lines'][0]['id'], 'quantity': 1, 'replacement_sku': target['sku']}]})
    assert response.status_code == 200, response.text
    request = response.json()
    s = system['client']('service'); w = system['client']('warehouse')
    assert s.post(f'/api/staff/returns/{request["id"]}/decision', json={'approved': True, 'reason': 'Chấp nhận đổi cỡ'}).status_code == 200
    response = w.post(f'/api/staff/returns/{request["id"]}/inspect', json={'return_line_id': request['lines'][0]['id'], 'receipt_ref': 'exchange-receipt-01', 'received': 1, 'accepted': 1, 'saleable': 1})
    assert response.status_code == 200, response.text
    exchange = response.json()['lines'][0]['exchange']
    assert exchange and exchange['status'] == 'Allocated'
    assert w.post(f'/api/staff/exchanges/{exchange["id"]}/dispatch', json={'scans': {target['sku']: 1}}).json()['pending_registration']
    system['tick']()
    assert w.post(f'/api/staff/exchanges/{exchange["id"]}/dispatch', json={'scans': {target['sku']: 1}}).status_code == 200
    with system['factory']() as db:
        assert db.get(Order, order['id']).status == 'Delivered'
        assert db.get(ReturnRequest, request['id']).status == 'Resolved'


def test_rbac_csrf_and_cross_customer_ownership(system):
    c = system['client']()
    order, _, _ = place(c)
    assert c.get('/api/staff/finance').status_code == 403
    assert c.post('/api/staff/users', json={'email': 'bad@example.test', 'password': 'passwordpassword', 'name': 'Bad actor', 'roles': ['admin']}).status_code == 403
    c.headers.pop('X-CSRF-Token')
    assert c.post(f'/api/orders/{order["id"]}/cancel').status_code == 403
    outsider = TestClient(app)
    response = outsider.post('/api/auth/register', json={'email': 'outsider@example.test', 'password': 'passwordpassword', 'name': 'Other customer'})
    outsider.headers['X-CSRF-Token'] = response.json()['csrf']
    assert outsider.get(f'/api/orders/{order["id"]}').status_code == 404
    assert outsider.post(f'/api/orders/{order["id"]}/cancel').status_code == 404
    assert outsider.post('/api/auth/register', json={'email': 'evil@example.test', 'name': 'Evil', 'password': 'passwordpassword', 'roles': ['admin']}).status_code == 422
    outsider.close()


def test_stock_receipt_idempotence_and_negative_guard(system):
    c = system['client']('warehouse')
    item = c.get('/api/staff/inventory').json()[0]
    payload = {'sku': item['sku'], 'quantity': 3, 'damaged': 1, 'reason': 'Phiếu nhập thử', 'reference': 'receipt-unique-01'}
    one = c.post('/api/staff/inventory/movements', json=payload)
    assert one.status_code == 200
    assert c.post('/api/staff/inventory/movements', json=payload).json()['id'] == one.json()['id']
    assert c.post('/api/staff/inventory/movements', json={**payload, 'quantity': 4}).status_code == 409
    assert c.post('/api/staff/inventory/movements', json={**payload, 'reference': 'bad-negative', 'quantity': -100000}).status_code == 409


def test_discount_unit_arithmetic_preserves_total():
    line = OrderLine(quantity=3, unit_price=399000, discount=70000)
    assert [unit_net(line, i) for i in range(3)] == [375666, 375667, 375667]
    assert sum(unit_net(line, i) for i in range(3)) == 3*399000-70000


def test_ai_search_recommendation_and_policy_grounding(system):
    c = system['client']()
    result = c.get('/api/ai/search?q=so%20mi%20linen&size=M&colour=Ngà&max_price=500000')
    assert result.status_code == 200, result.text
    assert result.json()['items']
    for p in result.json()['items']:
        assert any(v['size'] == 'M' and v['colour'] == 'Ngà' and v['price'] <= 500000 and v['available'] > 0 for v in p['variants'])
    p = result.json()['items'][0]
    rec = c.get(f'/api/ai/recommend/{p["id"]}').json()
    assert all(x['id'] != p['id'] for x in rec['items'])
    assert c.get('/api/ai/search?q=zzqqxx998811').json()['items'] == []
    advice = c.post('/api/ai/advice', json={'question': 'Chính sách đổi trả và hoàn tiền trong bao lâu?'})
    assert advice.status_code == 200 and advice.json()['sources']
    assert '14' in advice.json()['answer']
    assert c.post('/api/ai/advice', json={'question': 'zxqv998877'}).json()['mode'] == 'handoff'


def test_invalid_webhook_and_optional_unconfigured_features(system):
    c = system['client']()
    assert c.post('/api/webhooks/stripe', content=b'{}', headers={'stripe-signature': 'bad'}).status_code == 400
    assert c.post('/api/webhooks/carrier', content=b'{}', headers={'X-Carrier-Signature': 'bad'}).status_code == 400
    assert c.post('/api/ai/voice', files={'file': ('demo.wav', b'invalid', 'audio/wav')}).status_code == 503
    assert c.post('/api/ai/image', files={'file': ('bad.txt', b'invalid', 'text/plain')}).status_code == 422


def test_reports_separate_order_cash_and_refund(system):
    c, order, sku, _ = paid(system)
    assert c.post(f'/api/orders/{order["id"]}/cancel').status_code == 200
    system['tick']()
    f = system['client']('finance')
    result = f.get('/api/staff/reports').json()
    assert result['order_value'] == order['total']
    assert result['captured'] == order['total']
    assert result['refunded'] == order['total']
    assert result['net_cash'] == 0
    assert result['timezone'] == 'Asia/Bangkok'
