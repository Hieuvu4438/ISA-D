import hashlib
import hmac
import json
from fastapi.testclient import TestClient
from sqlalchemy import select, func
from app.models import *
from app.config import settings
from app.worker import process_inbox
from conftest import place, paid, delivered


def test_revoking_staff_invalidates_existing_session(system):
    admin = system['client']('admin')
    warehouse = system['client']('warehouse')
    users = admin.get('/api/staff/users').json()
    target = next(x for x in users if x['email'] == 'warehouse@atelier.local')
    assert admin.patch(f'/api/staff/users/{target["id"]}', json={'active': False, 'roles': ['warehouse']}).status_code == 200
    assert warehouse.get('/api/staff/inventory').status_code == 401


def test_address_snapshot_is_not_mutated_with_profile(system):
    c = system['client']()
    order, _, _ = place(c)
    address = c.get('/api/addresses').json()[0]
    assert c.put('/api/addresses/'+address['id'], json={'recipient': 'New Name', 'phone': '0909999999', 'line': '999 Different Address', 'city': 'Hồ Chí Minh'}).status_code == 200
    snapshot = c.get('/api/orders/'+order['id']).json()['address']
    assert snapshot == order['address']


def test_non_delivery_refund_requires_carrier_evidence_and_physical_restock(system):
    c, order, sku, _ = paid(system)
    w = system['client']('warehouse'); s = system['client']('service')
    order = w.post(f'/api/staff/orders/{order["id"]}/transition', json={'action': 'pack', 'version': order['version']}).json()
    payload = {'action': 'dispatch', 'version': order['version'], 'scans': {sku: 1}}
    w.post(f'/api/staff/orders/{order["id"]}/transition', json=payload)
    system['tick']()
    order = w.post(f'/api/staff/orders/{order["id"]}/transition', json=payload).json()
    close = {'action': 'close_failure', 'version': order['version'], 'evidence': 'Verified carrier permanent loss report'}
    assert s.post(f'/api/staff/orders/{order["id"]}/transition', json=close).status_code == 409
    with system['factory']() as db:
        before = db.get(Inventory, sku).on_hand
    assert w.post('/api/demo/carrier', json={'event_id': 'carrier-return-test', 'tracking_ref': order['shipment']['tracking_ref'], 'status': 'ReturnedToSender', 'occurred_at': now()}).status_code == 200
    system['tick']()
    assert s.post(f'/api/staff/orders/{order["id"]}/transition', json=close).status_code == 200
    with system['factory']() as db:
        assert db.get(Inventory, sku).on_hand == before
        assert db.scalar(select(Refund)).amount == order['total']
    receipt = {'receipt_ref': 'carrier-receipt-test', 'quantities': {sku: 1}, 'damaged': {}}
    assert w.post(f'/api/staff/shipments/{order["id"]}/receipt', json=receipt).status_code == 200
    assert w.post(f'/api/staff/shipments/{order["id"]}/receipt', json=receipt).status_code == 200
    assert w.post(f'/api/staff/shipments/{order["id"]}/receipt', json={**receipt, 'receipt_ref': 'different-extra-receipt'}).status_code == 409
    with system['factory']() as db:
        assert db.get(Inventory, sku).on_hand == before+1


def test_old_carrier_events_cannot_undo_delivery(system):
    c, order, sku, _ = delivered(system)
    w = system['client']('warehouse')
    assert w.post('/api/demo/carrier', json={'event_id': 'late-old-transit', 'tracking_ref': order['shipment']['tracking_ref'], 'status': 'InTransit', 'occurred_at': order['created_at']}).status_code == 200
    system['tick']()
    final = c.get('/api/orders/'+order['id']).json()
    assert final['status'] == final['shipment']['status'] == 'Delivered'


def test_return_window_and_price_mismatch(system):
    c, order, sku, product = delivered(system)
    other = next(v for v in product['variants'] if v['sku'] != sku)
    with system['factory'].begin() as db:
        db.get(Variant, other['sku']).price += 1000
    payload = {'request_key': 'bad-exchange-key', 'reason': 'Yêu cầu đổi cỡ', 'remedy': 'exchange', 'lines': [{'order_line_id': order['lines'][0]['id'], 'quantity': 1, 'replacement_sku': other['sku']}]}
    assert c.post(f'/api/orders/{order["id"]}/returns', json=payload).status_code == 409
    with system['factory'].begin() as db:
        db.get(Order, order['id']).delivered_at = now()-15*86400
    assert c.post(f'/api/orders/{order["id"]}/returns', json={**payload, 'remedy': 'refund'}).status_code == 409


def test_unavailable_exchange_prompts_choice_then_refund(system):
    c, order, sku, product = delivered(system)
    target = next(v for v in product['variants'] if v['sku'] != sku)
    with system['factory'].begin() as db:
        db.get(Inventory, target['sku']).on_hand = 0
    payload = {'request_key': 'no-stock-exchange', 'reason': 'Đổi cỡ khi còn điều kiện', 'remedy': 'exchange', 'lines': [{'order_line_id': order['lines'][0]['id'], 'quantity': 1, 'replacement_sku': target['sku']}]}
    request = c.post(f'/api/orders/{order["id"]}/returns', json=payload).json()
    s = system['client']('service'); w = system['client']('warehouse')
    assert s.post(f'/api/staff/returns/{request["id"]}/decision', json={'approved': True, 'reason': 'Đủ điều kiện nhận'}).status_code == 200
    response = w.post(f'/api/staff/returns/{request["id"]}/inspect', json={'return_line_id': request['lines'][0]['id'], 'receipt_ref': 'no-stock-receipt', 'received': 1, 'accepted': 1, 'saleable': 1})
    assert response.json()['status'] == 'AwaitingChoice'
    assert c.post(f'/api/returns/{request["id"]}/choice', json={'remedy': 'refund'}).json()['status'] == 'Inspected'


def test_signed_stripe_callback_deduplicates_durable_receipt(system, monkeypatch):
    c = system['client']()
    order, sku, _ = place(c)
    system['tick']()
    with system['factory']() as db:
        payment = db.scalar(select(Payment))
        payload = {'id': 'evt-signed-test', 'type': 'checkout.session.completed', 'data': {'object': {
            'id': payment.provider_ref, 'metadata': {'payment_id': payment.id}, 'amount_total': payment.amount,
            'currency': 'vnd', 'payment_status': 'paid'}}}
    raw = json.dumps(payload).encode()
    monkeypatch.setattr(settings, 'stripe_webhook_secret', 'test-secret-no-real-credentials')
    timestamp = now()
    signature = hmac.new(settings.stripe_webhook_secret.encode(), str(timestamp).encode()+b'.'+raw, hashlib.sha256).hexdigest()
    headers = {'stripe-signature': f't={timestamp},v1={signature}'}
    for _ in range(2):
        assert c.post('/api/webhooks/stripe', content=raw, headers=headers).status_code == 200
    with system['factory']() as db:
        assert db.scalar(select(func.count()).select_from(InboxEvent).where(InboxEvent.event_id == 'evt-signed-test')) == 1
    system['tick']()
    assert c.get('/api/orders/'+order['id']).json()['status'] == 'Confirmed'
