"""Durable inbox/outbox runner with leases, retries and provider reconciliation."""
import time
from sqlalchemy import select, or_
from .db import SessionLocal
from .models import *
from . import services as svc
from .adapters import payment_adapter, register_shipment, email_notice


def next_command(factory):
    with factory.begin() as db:
        command = db.scalar(select(Outbox).where(Outbox.status.in_(['Pending', 'Retry', 'Processing']),
                                                Outbox.next_retry <= now()).order_by(Outbox.created_at).with_for_update(skip_locked=True))
        if not command:
            return None
        command.status = 'Processing'
        command.attempts += 1
        command.next_retry = now()+120
        return svc.record(command)


def perform(command, factory):
    kind, data = command['kind'], command['payload']
    # Read a snapshot then release the DB transaction before provider I/O.
    with factory() as db:
        if kind == 'payment':
            payment = db.get(Payment, data['payment_id'])
            order = db.get(Order, payment.order_id)
            if order.status != 'PendingPayment' or order.expires_at <= now():
                return {'skip': True}
            db.expunge(payment); db.expunge(order)
        elif kind == 'refund':
            refund = db.get(Refund, data['refund_id'])
            payment = db.get(Payment, refund.payment_id)
            if refund.status == 'Succeeded':
                return {'skip': True}
            db.expunge(refund); db.expunge(payment)
        elif kind == 'shipment':
            order = db.get(Order, data['order_id'])
            if order.status != 'Packing':
                return {'skip': True}
            lines = [{'sku': x.sku, 'quantity': x.quantity} for x in db.scalars(select(OrderLine).where(OrderLine.order_id == order.id))]
            db.expunge(order)
        elif kind == 'exchange_shipment':
            exchange = db.get(Exchange, data['exchange_id'])
            request = db.get(ReturnRequest, db.get(ReturnLine, exchange.return_line_id).request_id)
            order = db.get(Order, request.order_id)
            if exchange.status != 'Allocated':
                return {'skip': True}
            lines = [{'sku': exchange.sku, 'quantity': exchange.quantity}]
            db.expunge(order)
        elif kind == 'notify':
            user = db.get(User, data['user_id'])
            email = user.email
        elif kind == 'cancel_payment':
            payments = db.scalars(select(Payment).where(Payment.order_id == data['order_id'])).all()
            for p in payments:
                db.expunge(p)
        elif kind == 'reconcile':
            payment = db.get(Payment, data['payment_id'])
            db.expunge(payment)
        elif kind == 'index':
            return {}
        else:
            raise ValueError(f'Unknown command kind {kind}')
    if kind == 'payment':
        return payment_adapter().create(payment, order)
    if kind == 'refund':
        return payment_adapter().refund(refund, payment)
    if kind in ['shipment', 'exchange_shipment']:
        return {'tracking_ref': register_shipment(order, lines, command['operation_key'])}
    if kind == 'notify':
        email_notice(email, data['message'])
    if kind == 'cancel_payment':
        for payment in payments:
            if payment.status != 'Succeeded':
                payment_adapter().cancel(payment)
        return {}
    if kind == 'reconcile':
        return {'event': payment_adapter().reconcile(payment)}
    return {}


def complete(command, result, factory):
    with factory.begin() as db:
        row = svc.lock(db, Outbox, command['id'])
        if row.status == 'Done':
            return
        data, kind = command['payload'], command['kind']
        if not result.get('skip'):
            if kind == 'payment':
                payment = db.get(Payment, data['payment_id'])
                order = svc.lock(db, Order, payment.order_id)
                payment.provider_ref = result['provider_ref']
                payment.hosted_url = result['hosted_url']
                if order.status in ['Cancelled', 'Expired']:
                    svc.enqueue(db, f'cancel-created:{payment.id}', 'cancel_payment', order_id=order.id)
            elif kind == 'refund':
                refund = svc.lock(db, Refund, data['refund_id'])
                refund.provider_ref = result['provider_ref']
                refund.status = result['status']
                if refund.status == 'Succeeded':
                    refund.completed_at = now()
                    if refund.request_id:
                        db.get(ReturnRequest, refund.request_id).status = 'Resolved'
                    order = db.get(Order, db.get(Payment, refund.payment_id).order_id)
                    svc.notify(db, order, f'notice:refund:{refund.id}', f'Đã hoàn {refund.amount:,} VND.')
            elif kind == 'shipment':
                order = svc.lock(db, Order, data['order_id'])
                if not db.scalar(select(Shipment).where(Shipment.order_id == order.id)):
                    db.add(Shipment(order_id=order.id, tracking_ref=result['tracking_ref']))
            elif kind == 'exchange_shipment':
                exchange = svc.lock(db, Exchange, data['exchange_id'])
                exchange.tracking_ref = result['tracking_ref']
            elif kind == 'notify':
                if not db.scalar(select(Notification).where(Notification.operation_key == row.operation_key)):
                    db.add(Notification(user_id=data['user_id'], operation_key=row.operation_key, message=data['message']))
            elif kind == 'reconcile' and result.get('event'):
                event_id = f"reconcile:{data['payment_id']}:capture"
                if not db.scalar(select(InboxEvent).where(InboxEvent.provider == 'payment', InboxEvent.event_id == event_id)):
                    db.add(InboxEvent(provider='payment', event_id=event_id, payload=result['event']))
        row.status = 'Done'
        row.error = None


def process_inbox(factory, limit):
    count = 0
    for _ in range(limit):
        with factory.begin() as db:
            event = db.scalar(select(InboxEvent).where(InboxEvent.status.in_(['Pending', 'Retry']), InboxEvent.next_retry <= now())
                              .order_by(InboxEvent.created_at).with_for_update(skip_locked=True))
            if not event:
                break
            event.attempts += 1
            try:
                with db.begin_nested():
                    if event.provider == 'payment':
                        svc.apply_payment_event(db, event)
                    elif event.provider == 'carrier':
                        svc.apply_carrier_event(db, event.payload)
                    elif event.provider == 'refund':
                        p = event.payload
                        refund = db.scalar(select(Refund).where(Refund.provider_ref == p['provider_ref']).with_for_update())
                        if not refund or refund.amount != p['amount'] or p['currency'] != 'VND':
                            raise ValueError('Refund reference/amount/currency mismatch')
                        if p['status'] == 'Succeeded':
                            refund.status = 'Succeeded'
                            refund.completed_at = now()
                            if refund.request_id:
                                db.get(ReturnRequest, refund.request_id).status = 'Resolved'
                            order = db.get(Order, db.get(Payment, refund.payment_id).order_id)
                            svc.notify(db, order, f'notice:refund:{refund.id}', f'Đã hoàn {refund.amount:,} VND.')
                        elif refund.status != 'Succeeded':
                            refund.status = p['status']
                    db.flush()
                event.status, event.error = 'Done', None
            except Exception as exc:
                event.status = 'Exception' if isinstance(exc, ValueError) or event.attempts >= 8 else 'Retry'
                event.error = str(exc)[:500]
                event.next_retry = now()+min(3600, 2**event.attempts*5)
            count += 1
    return count


def run_once(factory=SessionLocal, limit=30):
    with factory.begin() as db:
        ids = db.scalars(select(Order.id).where(Order.status == 'PendingPayment', Order.expires_at <= now()).limit(limit)).all()
        for order_id in ids:
            svc.expire_order(db, svc.lock(db, Order, order_id))
    commands = 0
    for _ in range(limit):
        command = next_command(factory)
        if not command:
            break
        try:
            result = perform(command, factory)
            complete(command, result, factory)
        except Exception as exc:
            with factory.begin() as db:
                row = db.get(Outbox, command['id'])
                row.status = 'Exception' if row.attempts >= 8 else 'Retry'
                row.error = f'{type(exc).__name__}: {str(exc)[:300]}'
                row.next_retry = now()+min(3600, 2**row.attempts*5)
        commands += 1
    return {'commands': commands, 'events': process_inbox(factory, limit)}


def main():
    while True:
        try:
            run_once()
        except Exception as exc:
            print(f'worker loop: {type(exc).__name__}', flush=True)
        time.sleep(3)


if __name__ == '__main__':
    main()
