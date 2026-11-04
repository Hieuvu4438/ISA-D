import sys
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.main import app
import app.main as api_module
from app.db import Base, get_db, make_engine
from app.seed import seed, DEMO_PASSWORD
from app.worker import run_once


@pytest.fixture
def system(tmp_path, monkeypatch):
    engine = make_engine(f'sqlite:///{tmp_path / "test.db"}')
    Base.metadata.create_all(engine)
    factory = sessionmaker(engine, expire_on_commit=False)
    with factory.begin() as db:
        seed(db)

    def dependency():
        with factory() as db:
            try:
                yield db
                db.commit()
            except Exception:
                db.rollback()
                raise

    app.dependency_overrides[get_db] = dependency
    monkeypatch.setattr(api_module, 'run_once', lambda: run_once(factory))
    clients = []

    def client(role='customer'):
        c = TestClient(app)
        clients.append(c)
        response = c.post('/api/auth/login', json={'email': f'{role}@atelier.local', 'password': DEMO_PASSWORD})
        assert response.status_code == 200, response.text
        c.headers['X-CSRF-Token'] = response.json()['csrf']
        return c

    yield {'client': client, 'factory': factory, 'tick': lambda: run_once(factory), 'app': app}
    for c in clients:
        c.close()
    app.dependency_overrides.clear()
    engine.dispose()


def prepare_order(c, quantity=1, sku=None):
    product = next(p for p in c.get('/api/products').json() if p['slug'] == 'linen-shirt')
    sku = sku or next(v['sku'] for v in product['variants'] if v['size'] == 'M' and v['colour'] == 'Ngà')
    cart = c.get('/api/cart').json()
    response = c.put('/api/cart', json={'sku': sku, 'quantity': quantity, 'revision': cart['revision']})
    assert response.status_code == 200, response.text
    address = c.get('/api/addresses').json()[0]
    quote = c.post('/api/checkout/quote', json={'address_id': address['id']}).json()
    payload = {'address_id': address['id'], 'quote_hash': quote['quote_hash'], 'revision': quote['revision'], 'request_key': 'test-order-key-0001'}
    return payload, sku, product


def place(c, quantity=1):
    payload, sku, product = prepare_order(c, quantity)
    response = c.post('/api/checkout', json=payload)
    assert response.status_code == 200, response.text
    return response.json(), sku, product


def paid(system, quantity=1):
    c = system['client']()
    order, sku, product = place(c, quantity)
    system['tick']()
    assert c.post(f'/api/demo/orders/{order["id"]}/pay').status_code == 200
    system['tick'](); system['tick']()
    order = c.get(f'/api/orders/{order["id"]}').json()
    assert order['status'] == 'Confirmed', order
    return c, order, sku, product


def delivered(system, quantity=1):
    c, order, sku, product = paid(system, quantity)
    w = system['client']('warehouse')
    response = w.post(f'/api/staff/orders/{order["id"]}/transition', json={'action': 'pack', 'version': order['version']})
    assert response.status_code == 200, response.text
    order = response.json()
    payload = {'action': 'dispatch', 'version': order['version'], 'scans': {sku: quantity}}
    assert w.post(f'/api/staff/orders/{order["id"]}/transition', json=payload).json()['pending_registration']
    system['tick']()
    response = w.post(f'/api/staff/orders/{order["id"]}/transition', json=payload)
    assert response.status_code == 200, response.text
    order = response.json()
    from app.models import now
    response = w.post('/api/demo/carrier', json={'event_id': 'delivery-test-001', 'tracking_ref': order['shipment']['tracking_ref'], 'status': 'Delivered', 'occurred_at': now()})
    assert response.status_code == 200, response.text
    system['tick']()
    order = c.get(f'/api/orders/{order["id"]}').json()
    assert order['status'] == 'Delivered'
    return c, order, sku, product
