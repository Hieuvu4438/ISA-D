"""L2 Application Service (Column 5) — ReturnRemedyService (UC08, UC13, UC14, UC17, BR09-BR13)."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal
import json

from atelier.application.port.gateways import IPaymentGateway
from atelier.application.port.repositories import (
    ICartOrderRepository,
    ICatalogueRepository,
    IUnitOfWork,
)
from atelier.domain.aftersales_ai import (
    ExchangeRemedy,
    Inspection,
    OutboxCommand,
    RefundRemedy,
    ReturnLine,
    ReturnRequest,
    Review,
)
from atelier.domain.enums import OrderStatus, ReturnStatus
from atelier.domain.exceptions import DomainError, ReturnPolicyViolationError
from atelier.domain.inventory import StockReservation
from atelier.domain.value_objects import Money


class ReturnRemedyService:
    """Enforces 14-day return window (BR09), physical inspection restock (BR10), equal-price exchange (BR11), and refund cap (BR12)."""

    RETURN_WINDOW_DAYS = 14

    def __init__(
        self,
        orders: ICartOrderRepository,
        catalogue: ICatalogueRepository,
        payment_gateway: IPaymentGateway,
        uow: IUnitOfWork,
    ) -> None:
        self._orders = orders
        self._catalogue = catalogue
        self._gateway = payment_gateway
        self._uow = uow

    def submit_return(
        self,
        customer_id: int,
        order_id: int,
        order_line_id: int,
        qty: int,
        reason_code: str,
        now: datetime | None = None,
    ) -> ReturnRequest:
        ref = now or datetime.now(timezone.utc)
        order = self._orders.find_order_by_id(order_id)
        if order is None or order.customer_id != customer_id:
            raise DomainError("Order not found for customer")
        if order.status != OrderStatus.DELIVERED or order.delivered_at is None:
            raise ReturnPolicyViolationError("BR09: Returns require Delivered order status")
        if ref > order.delivered_at + timedelta(days=self.RETURN_WINDOW_DAYS):
            raise ReturnPolicyViolationError("BR09: 14-day post-delivery return window expired")

        target_line = next((ln for ln in order.lines if ln.order_line_id == order_line_id), None)
        if target_line is None or qty <= 0 or qty > target_line.qty:
            raise ReturnPolicyViolationError("Invalid order line or return quantity")

        self._uow.begin()
        try:
            req = ReturnRequest(
                return_id=None,
                order_id=order_id,
                customer_id=customer_id,
                reason_code=reason_code,
                status=ReturnStatus.APPROVED,
                requested_at=ref,
                lines=[
                    ReturnLine(
                        return_line_id=None,
                        return_id=None,
                        order_line_id=order_line_id,
                        requested_qty=qty,
                        unit_ordinal=1,
                        reason_note=reason_code,
                    )
                ],
            )
            saved = self._orders.save_return_request(req)
            self._uow.commit()
            return saved
        except Exception:
            self._uow.rollback()
            raise

    def inspect_return(
        self,
        return_id: int,
        return_line_id: int,
        inspector_id: int,
        received_qty: int,
        saleable_qty: int,
        condition_note: str = "",
    ) -> Inspection:
        """BR10: Record warehouse inspection and restock ONLY saleable units into InventoryBalance."""
        insp = Inspection(
            inspection_id=None,
            return_line_id=return_line_id,
            inspector_id=inspector_id,
            received_qty=received_qty,
            saleable_qty=saleable_qty,
            condition_note=condition_note,
        )
        self._uow.begin()
        try:
            req = self._orders.find_return_by_id(return_id)
            if req is None:
                raise DomainError(f"ReturnRequest {return_id} not found")
            order = self._orders.find_order_by_id(req.order_id)
            assert order is not None
            rline = next((rl for rl in req.lines if rl.return_line_id == return_line_id), None)
            if rline is None:
                raise DomainError(f"ReturnLine {return_line_id} not found")
            oline = next(ol for ol in order.lines if ol.order_line_id == rline.order_line_id)

            saved_insp = self._orders.save_inspection(insp)
            balances = self._orders.lock_balances_sorted([oline.sku_snapshot])
            if balances:
                if saleable_qty > 0:
                    balances[0].restock_saleable(saleable_qty)
                if insp.damaged_qty() > 0:
                    balances[0].log_damaged(insp.damaged_qty())
                self._orders.save_balance(balances[0])

            req.status = ReturnStatus.INSPECTED
            self._orders.save_return_request(req)
            self._uow.commit()
            return saved_insp
        except Exception:
            self._uow.rollback()
            raise

    def allocate_exchange(self, return_id: int, replacement_sku: str, operation_key: str) -> ExchangeRemedy:
        """BR11: Equal-price SKU replacement reserved atomically after inspection."""
        self._uow.begin()
        try:
            req = self._orders.find_return_by_id(return_id)
            if req is None or req.status != ReturnStatus.INSPECTED:
                raise ReturnPolicyViolationError("BR10/BR11: Return must pass physical inspection before exchange")
            order = self._orders.find_order_by_id(req.order_id)
            assert order is not None
            rline = req.lines[0]
            orig_line = next(ol for ol in order.lines if ol.order_line_id == rline.order_line_id)

            rep_var = self._catalogue.find_variant_by_sku(replacement_sku)
            if rep_var is None or not rep_var.active:
                raise ReturnPolicyViolationError(f"Replacement SKU {replacement_sku} is unavailable")
            if rep_var.unit_price != orig_line.unit_price:
                raise ReturnPolicyViolationError(
                    f"BR11: Exchange requires equal unit price ({rep_var.unit_price.amount} != {orig_line.unit_price.amount})"
                )

            balances = self._orders.lock_balances_sorted([rep_var.sku])
            if not balances:
                raise ReturnPolicyViolationError(f"No inventory balance for {replacement_sku}")
            balances[0].reserve(rline.requested_qty)
            self._orders.save_balance(balances[0])
            self._orders.save_reservation(
                StockReservation(
                    reservation_id=None,
                    order_id=order.order_id or 0,
                    sku=rep_var.sku,
                    qty=rline.requested_qty,
                    kind="Exchange",
                    status="Active",
                    operation_key=f"exch:{operation_key}",
                    expires_at=datetime.now(timezone.utc) + timedelta(days=7),
                )
            )

            remedy = ExchangeRemedy(
                remedy_id=None,
                return_id=return_id,
                operation_key=operation_key,
                status="Allocated",
                replacement_variant_id=rep_var.variant_id or 0,
                replacement_sku=rep_var.sku,
            )
            saved = self._orders.save_remedy(remedy)
            req.status = ReturnStatus.COMPLETED
            self._orders.save_return_request(req)
            self._uow.commit()
            assert isinstance(saved, ExchangeRemedy)
            return saved
        except Exception:
            self._uow.rollback()
            raise

    def commit_refund(self, return_id: int, amount: Money, operation_key: str) -> RefundRemedy:
        """BR12: Commit RefundRemedy strictly capped by cumulative net paid on the order."""
        self._uow.begin()
        try:
            req = self._orders.find_return_by_id(return_id)
            if req is None or req.status != ReturnStatus.INSPECTED:
                raise ReturnPolicyViolationError("BR10/BR12: Return must be inspected before refund")
            order = self._orders.find_order_by_id(req.order_id)
            payment = self._orders.find_payment_by_order(req.order_id)
            if order is None or payment is None:
                raise DomainError("Order or payment not found")

            already_refunded = Decimal(self._orders.total_refunded_for_order(req.order_id))
            net_cap = (order.subtotal - order.discount_total).amount
            if already_refunded + amount.amount > net_cap:
                raise ReturnPolicyViolationError(
                    f"BR12: Refund {amount.amount} exceeds remaining cap {net_cap - already_refunded}"
                )

            remedy = RefundRemedy(
                remedy_id=None,
                return_id=return_id,
                operation_key=operation_key,
                status="Queued",
                refund_amount=amount,
                payment_id=payment.payment_id or 0,
            )
            remedy.provider_refund_ref = self._gateway.execute_refund(remedy)
            remedy.status = "Executed"
            saved = self._orders.save_remedy(remedy)

            self._uow.enqueue_outbox(
                OutboxCommand(
                    outbox_id=None,
                    command_type="NotifyRefundCompleted",
                    aggregate_id=return_id,
                    idempotency_key=f"refund:{operation_key}",
                    payload_json=json.dumps({"return_id": return_id, "amount": str(amount.amount)}),
                )
            )
            req.status = ReturnStatus.COMPLETED
            self._orders.save_return_request(req)
            self._uow.commit()
            assert isinstance(saved, RefundRemedy)
            return saved
        except Exception:
            self._uow.rollback()
            raise

    def submit_verified_review(self, customer_id: int, order_id: int, order_line_id: int, rating: int, comment: str) -> Review:
        """BR13: Only verified buyers of a Delivered OrderLine may submit a product review."""
        order = self._orders.find_order_by_id(order_id)
        if order is None or order.customer_id != customer_id or order.status != OrderStatus.DELIVERED:
            raise ReturnPolicyViolationError("BR13: Reviews require a Delivered order owned by the customer")
        oline = next((ln for ln in order.lines if ln.order_line_id == order_line_id), None)
        if oline is None:
            raise ReturnPolicyViolationError("Order line not found on order")
        var = self._catalogue.find_variant_by_sku(oline.sku_snapshot)
        assert var is not None

        self._uow.begin()
        try:
            rev = Review(
                review_id=None,
                customer_id=customer_id,
                product_id=var.product_id,
                order_line_id=order_line_id,
                rating=rating,
                comment=comment,
            )
            saved = self._orders.save_review(rev)
            self._uow.commit()
            return saved
        except Exception:
            self._uow.rollback()
            raise
