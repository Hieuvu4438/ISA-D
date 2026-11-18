"""Check the two checkout interactions against real service calls and SQLite."""

from functools import wraps
import json
from types import SimpleNamespace

import pytest
from sqlalchemy import event, func, select

from app import db as db_module, services, worker
from app.models import CartLine, Inventory, Order, OrderLine, Outbox, Payment, Reservation
from conftest import prepare_order


@pytest.fixture
def request_transaction(system, monkeypatch):
    # Use the production request dependency with an isolated fixture database.
    system['app'].dependency_overrides.pop(db_module.get_db)
    monkeypatch.setattr(db_module, 'SessionLocal', system['factory'])
    return system


def watch(monkeypatch, module, name, trace, describe):
    original = getattr(module, name)

    @wraps(original)
    def observed(*args, **kwargs):
        trace.append(describe(args, kwargs))
        return original(*args, **kwargs)

    monkeypatch.setattr(module, name, observed)


def test_checkout_commit_replay_and_worker_order(request_transaction, monkeypatch, record_property):
    system = request_transaction
    customer = system['client']()
    payload, sku, _ = prepare_order(customer, quantity=2)
    trace = []
    watch(monkeypatch, services, 'checkout', trace, lambda *_: 'checkout')
    watch(monkeypatch, services, 'lock', trace, lambda args, _: f'lock:{args[1].__name__}')
    watch(monkeypatch, services, 'quote', trace, lambda *_: 'recompute quote')
    watch(monkeypatch, services, 'enqueue', trace, lambda args, _: f'enqueue:{args[2]}')
    watch(monkeypatch, services, 'order_record', trace, lambda *_: 'serialize order')
    engine = system['factory'].kw['bind']

    def record_commit(_connection):
        trace.append('transaction commit')

    event.listen(engine, 'commit', record_commit)
    try:
        first = customer.post('/api/checkout', json=payload)
        assert first.status_code == 200, first.text
        assert trace == ['checkout', 'lock:User', 'recompute quote', 'lock:Inventory',
                         'enqueue:payment', 'serialize order', 'transaction commit']
        record_property('new_checkout_trace', json.dumps(trace))
        order = first.json()
        assert order['status'] == 'PendingPayment'
        assert order['payments'][0]['provider_ref'] is None

        trace.clear()
        replay = customer.post('/api/checkout', json=payload)
        assert replay.status_code == 200 and replay.json()['id'] == order['id']
        assert trace == ['checkout', 'lock:User', 'serialize order', 'transaction commit']
        record_property('replay_trace', json.dumps(trace))
    finally:
        event.remove(engine, 'commit', record_commit)

    with system['factory']() as db:
        assert db.scalar(select(func.count()).select_from(Order)) == 1
        assert db.scalar(select(func.count()).select_from(OrderLine)) == 1
        assert db.scalar(select(func.count()).select_from(Reservation)) == 1
        assert db.scalar(select(func.count()).select_from(Payment)) == 1
        assert db.get(Inventory, sku).reserved == 2
        assert db.scalar(select(func.count()).select_from(CartLine)) == 0
        command = db.scalar(select(Outbox).where(Outbox.kind == 'payment'))
        assert command.status == 'Pending'
        assert command.operation_key == f"payment:{order['id']}"

    trace.clear()
    actual_adapter = worker.payment_adapter()

    def create(payment, paid_order):
        trace.append('adapter create')
        assert payment.operation_key == f"payment:{order['id']}"
        # Opening an independent session here also checks that provider I/O
        # starts outside the SQLite writer transaction.
        with system['factory']() as db:
            assert db.get(Order, paid_order.id).status == 'PendingPayment'
        return actual_adapter.create(payment, paid_order)

    monkeypatch.setattr(worker, 'payment_adapter', lambda: SimpleNamespace(create=create))
    watch(monkeypatch, worker, 'perform', trace, lambda *_: 'perform')
    watch(monkeypatch, worker, 'complete', trace, lambda *_: 'complete')
    assert system['tick']()['commands'] == 1
    assert trace == ['perform', 'adapter create', 'complete', 'lock:Outbox', 'lock:Order']
    record_property('payment_worker_trace', json.dumps(trace))
    with system['factory']() as db:
        assert db.scalar(select(Payment)).provider_ref
        assert db.scalar(select(Outbox).where(Outbox.kind == 'payment')).status == 'Done'


def test_checkout_rolls_back_after_writes(request_transaction, monkeypatch, record_property):
    system = request_transaction
    customer = system['client']()
    payload, sku, _ = prepare_order(customer, quantity=2)
    real_enqueue = services.enqueue

    def fail_after_flush(db, *args, **kwargs):
        real_enqueue(db, *args, **kwargs)
        db.flush()
        assert db.scalar(select(func.count()).select_from(Outbox).where(Outbox.kind == 'payment')) == 1
        assert db.get(Inventory, sku).reserved == 2
        raise RuntimeError('controlled failure after checkout writes')

    monkeypatch.setattr(services, 'enqueue', fail_after_flush)
    with pytest.raises(RuntimeError, match='controlled failure after checkout writes'):
        customer.post('/api/checkout', json=payload)

    with system['factory']() as db:
        for model in (Order, OrderLine, Reservation, Payment):
            assert db.scalar(select(func.count()).select_from(model)) == 0
        assert db.scalar(select(Outbox).where(Outbox.kind == 'payment')) is None
        assert db.get(Inventory, sku).reserved == 0
        assert db.scalar(select(CartLine)).quantity == 2
    assert customer.get('/api/cart').json()['revision'] == payload['revision']
    record_property('rollback_observation', 'flushed order/lines/holds/payment/outbox removed; cart and stock preserved')
