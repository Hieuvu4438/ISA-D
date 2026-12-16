"""L2 Application Service (Column 4) — PaymentReconciliationService (UC05, BR07, BR08)."""
from __future__ import annotations

import json

from atelier.application.port.gateways import IPaymentGateway
from atelier.application.port.repositories import ICartOrderRepository, IUnitOfWork
from atelier.domain.aftersales_ai import OutboxCommand
from atelier.domain.enums import OrderStatus, PaymentStatus
from atelier.domain.exceptions import DomainError, WebhookVerificationError
from atelier.domain.payment_fulfilment import Payment


class PaymentReconciliationService:
    """Verifies signed payment webhooks, transitions Order->Confirmed, and compensates late captures on Expired orders."""

    def __init__(
        self,
        orders: ICartOrderRepository,
        payment_gateway: IPaymentGateway,
        uow: IUnitOfWork,
    ) -> None:
        self._orders = orders
        self._gateway = payment_gateway
        self._uow = uow

    def apply_verified_webhook(self, raw_payload: str, signature: str) -> Payment:
        """BR07/BR08: Verify webhook signature, mark order paid, or enqueue compensating refund if already Expired."""
        if not self._gateway.verify_webhook(raw_payload, signature):
            raise WebhookVerificationError("Invalid payment provider webhook signature")

        data = json.loads(raw_payload)
        order_id = int(data["order_id"])
        external_ref = str(data["external_ref"])
        event_type = str(data.get("event_type", "payment.captured"))

        self._uow.begin()
        try:
            order = self._orders.find_order_by_id(order_id)
            payment = self._orders.find_payment_by_order(order_id)
            if order is None or payment is None:
                raise DomainError(f"Order/Payment not found for order_id={order_id}")

            # Idempotent webhook handling if already captured/compensated
            if payment.status in (PaymentStatus.CAPTURED, PaymentStatus.COMPENSATED):
                self._uow.commit()
                return payment

            if event_type == "payment.captured":
                if order.status == OrderStatus.PENDING_PAYMENT:
                    payment.mark_captured(external_ref)
                    order.mark_paid()
                    self._orders.save_payment(payment)
                    self._orders.save_order(order)
                elif order.status in (OrderStatus.EXPIRED, OrderStatus.CANCELLED):
                    # BR08: Late payment capture after 15m hold expired -> NEVER revive order; compensate via refund!
                    payment.external_ref = external_ref
                    payment.mark_compensated()
                    self._orders.save_payment(payment)
                    self._uow.enqueue_outbox(
                        OutboxCommand(
                            outbox_id=None,
                            command_type="CompensateLateCaptureRefund",
                            aggregate_id=order_id,
                            idempotency_key=f"compensate:{order_id}:{external_ref}",
                            payload_json=json.dumps({
                                "order_id": order_id,
                                "payment_id": payment.payment_id,
                                "external_ref": external_ref,
                                "amount": str(payment.amount.amount),
                            }),
                        )
                    )
            else:
                payment.status = PaymentStatus.FAILED
                self._orders.save_payment(payment)

            self._uow.commit()
            return payment
        except Exception:
            self._uow.rollback()
            raise
