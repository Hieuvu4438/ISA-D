"""L2 Application Service (Column 3) — CheckoutOrderService (UC03, UC04, UC06, UC07, BR01-BR06)."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal
import hashlib
import json
import uuid

from atelier.application.dto.contracts import CheckoutQuoteDTO, PlaceOrderCommand
from atelier.application.port.repositories import (
    IAccountRepository,
    ICartOrderRepository,
    ICatalogueRepository,
    IUnitOfWork,
)
from atelier.domain.aftersales_ai import OutboxCommand
from atelier.domain.commerce import Cart, CartLine, Order, OrderLine, VoucherRedemption
from atelier.domain.enums import OrderStatus
from atelier.domain.exceptions import (
    DomainError,
    OutOfStockError,
    StaleQuoteError,
    VoucherInvalidError,
)
from atelier.domain.inventory import StockReservation
from atelier.domain.payment_fulfilment import CardPayment, CashOnDelivery, EWalletPayment, Payment
from atelier.domain.value_objects import AddressSnapshot, Money


class CheckoutOrderService:
    """Enforces atomic checkout: BR01 idempotency, BR02 quote consent, BR03 sorted SKU locking, BR04 15m hold, BR05 voucher."""

    HOLD_MINUTES = 15
    FREE_SHIPPING_THRESHOLD = Decimal("2000000.00")
    STANDARD_SHIPPING_FEE = Decimal("35000.00")

    def __init__(
        self,
        orders: ICartOrderRepository,
        catalogue: ICatalogueRepository,
        accounts: IAccountRepository,
        uow: IUnitOfWork,
    ) -> None:
        self._orders = orders
        self._catalogue = catalogue
        self._accounts = accounts
        self._uow = uow

    def update_cart_line(self, customer_id: int, sku: str, qty: int) -> Cart:
        variant = self._catalogue.find_variant_by_sku(sku)
        if variant is None or not variant.active:
            raise DomainError(f"SKU {sku} is unavailable")
        if qty < 0:
            raise DomainError("Quantity cannot be negative")

        self._uow.begin()
        try:
            cart = self._orders.find_cart_by_customer(customer_id)
            cart.lines = [ln for ln in cart.lines if ln.sku != sku]
            if qty > 0:
                cart.lines.append(
                    CartLine(
                        cart_line_id=None,
                        cart_id=cart.cart_id or 0,
                        variant_id=variant.variant_id or 0,
                        sku=variant.sku,
                        qty=qty,
                        unit_price=variant.unit_price,
                    )
                )
            cart.revision += 1
            cart.updated_at = datetime.now(timezone.utc)
            saved = self._orders.save_cart(cart)
            self._uow.commit()
            return saved
        except Exception:
            self._uow.rollback()
            raise

    def _compute_quote_hash(
        self,
        customer_id: int,
        address_id: int,
        cart: Cart,
        voucher_code: str | None,
        grand_total: Money,
    ) -> str:
        payload = {
            "customer_id": customer_id,
            "address_id": address_id,
            "cart_revision": cart.revision,
            "lines": sorted([(ln.sku, ln.qty, str(ln.unit_price.amount)) for ln in cart.lines]),
            "voucher": (voucher_code or "").upper(),
            "grand_total": str(grand_total.amount),
        }
        return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()[:32]

    def build_quote(
        self,
        customer_id: int,
        address_id: int,
        voucher_code: str | None = None,
        now: datetime | None = None,
    ) -> CheckoutQuoteDTO:
        cart = self._orders.find_cart_by_customer(customer_id)
        if not cart.lines:
            raise DomainError("Cannot build checkout quote for an empty cart")
        addr = self._accounts.find_address(address_id)
        if addr is None or addr.customer_id != customer_id:
            raise DomainError("Shipping address does not belong to customer")

        subtotal = cart.subtotal()
        discount = Money.zero(subtotal.currency)
        if voucher_code:
            voucher = self._orders.find_voucher_by_code(voucher_code.strip().upper())
            if voucher is None:
                raise VoucherInvalidError(f"Unknown voucher code: {voucher_code}")
            if self._orders.has_customer_redeemed_voucher(customer_id, voucher.voucher_id or 0):
                raise VoucherInvalidError(f"Customer already redeemed voucher {voucher.code}")
            discount = voucher.compute_discount(subtotal, now=now)

        after_disc = subtotal - discount
        ship_amt = Decimal("0.00") if after_disc.amount >= self.FREE_SHIPPING_THRESHOLD else self.STANDARD_SHIPPING_FEE
        shipping = Money(ship_amt, subtotal.currency)
        grand_total = after_disc + shipping
        qhash = self._compute_quote_hash(customer_id, address_id, cart, voucher_code, grand_total)
        ref = now or datetime.now(timezone.utc)
        return CheckoutQuoteDTO(
            customer_id=customer_id,
            address_id=address_id,
            cart_revision=cart.revision,
            subtotal=subtotal,
            discount_total=discount,
            shipping_fee=shipping,
            grand_total=grand_total,
            voucher_code=voucher_code.strip().upper() if voucher_code else None,
            quote_hash=qhash,
            expires_at=ref + timedelta(minutes=self.HOLD_MINUTES),
        )

    def place_order_atomic(self, customer_id: int, cmd: PlaceOrderCommand, now: datetime | None = None) -> Order:
        """BR01-BR05 atomic order placement inside a single UnitOfWork transaction."""
        ref = now or datetime.now(timezone.utc)
        self._uow.begin()
        try:
            # BR01: Idempotent replay check
            existing = self._orders.find_order_by_key(customer_id, cmd.request_key)
            if existing is not None:
                self._uow.commit()
                return existing

            # BR02: Recompute authoritative quote and verify customer quote_hash consent
            quote = self.build_quote(customer_id, cmd.address_id, cmd.voucher_code, now=ref)
            if quote.quote_hash != cmd.quote_hash:
                raise StaleQuoteError("Cart, pricing, or address changed since quote was reviewed (409 Conflict)")

            cart = self._orders.find_cart_by_customer(customer_id)
            addr = self._accounts.find_address(cmd.address_id)
            assert addr is not None

            # BR03: Deterministic sorted SKU lock order to prevent deadlocks
            sorted_lines = sorted(cart.lines, key=lambda ln: ln.sku)
            skus = [ln.sku for ln in sorted_lines]
            balances = self._orders.lock_balances_sorted(skus)
            bal_by_sku = {b.sku: b for b in balances}

            for ln in sorted_lines:
                bal = bal_by_sku.get(ln.sku)
                if bal is None or bal.available_qty() < ln.qty:
                    raise OutOfStockError(f"Insufficient stock for SKU {ln.sku}")
                bal.reserve(ln.qty)
                self._orders.save_balance(bal)

            # Distribute order discount proportionally across lines for BR12 unit-ordinal refund math
            order_lines: list[OrderLine] = []
            remaining_disc = quote.discount_total.amount
            for idx, ln in enumerate(sorted_lines):
                if idx == len(sorted_lines) - 1:
                    line_disc = Money(remaining_disc, quote.subtotal.currency)
                elif quote.subtotal.amount > Decimal("0.00"):
                    share = (quote.discount_total.amount * ln.line_subtotal().amount / quote.subtotal.amount)
                    line_disc = Money(share, quote.subtotal.currency)
                    remaining_disc -= line_disc.amount
                else:
                    line_disc = Money.zero(quote.subtotal.currency)
                order_lines.append(
                    OrderLine(
                        order_line_id=None,
                        order_id=None,
                        variant_id=ln.variant_id,
                        sku_snapshot=ln.sku,
                        title_snapshot=ln.sku,
                        unit_price=ln.unit_price,
                        qty=ln.qty,
                        line_discount=line_disc,
                    )
                )

            order = Order(
                order_id=None,
                order_number=f"ATL-{uuid.uuid4().hex[:8].upper()}",
                customer_id=customer_id,
                request_key=cmd.request_key,
                quote_hash=quote.quote_hash,
                status=OrderStatus.PENDING_PAYMENT,
                subtotal=quote.subtotal,
                discount_total=quote.discount_total,
                shipping_fee=quote.shipping_fee,
                grand_total=quote.grand_total,
                placed_at=ref,
                lines=order_lines,
                shipping_address=AddressSnapshot(
                    snapshot_id=None,
                    order_id=None,
                    recipient_name=addr.recipient_name,
                    phone=addr.phone,
                    street_line=addr.street_line,
                    city=addr.city,
                ),
            )
            saved_order = self._orders.save_order(order)
            assert saved_order.order_id is not None

            # BR04: Persist 15-minute StockReservations linked to (OrderID, SKU)
            hold_until = ref + timedelta(minutes=self.HOLD_MINUTES)
            for ol in saved_order.lines:
                self._orders.save_reservation(
                    StockReservation(
                        reservation_id=None,
                        order_id=saved_order.order_id,
                        sku=ol.sku_snapshot,
                        qty=ol.qty,
                        kind="Checkout",
                        status="Active",
                        operation_key=f"hold:{saved_order.order_id}:{ol.sku_snapshot}",
                        expires_at=hold_until,
                    )
                )

            # BR05: Record VoucherRedemption & increment usage counter atomically
            if quote.voucher_code:
                voucher = self._orders.find_voucher_by_code(quote.voucher_code)
                if voucher is not None:
                    voucher.used_count += 1
                    self._orders.save_voucher(voucher)
                    self._orders.save_redemption(
                        VoucherRedemption(
                            redemption_id=None,
                            voucher_id=voucher.voucher_id or 0,
                            customer_id=customer_id,
                            order_id=saved_order.order_id,
                            discount_applied=quote.discount_total,
                            redeemed_at=ref,
                        )
                    )

            # Create polymorphic Payment subtype & enqueue Transactional Outbox command
            payment: Payment
            method = cmd.payment_method.upper()
            idem = f"pay:{saved_order.order_id}:{cmd.request_key}"
            if method == "EWALLET":
                payment = EWalletPayment(None, saved_order.order_id, "VNPAY", quote.grand_total, idempotency_key=idem)
            elif method == "COD":
                payment = CashOnDelivery(None, saved_order.order_id, "COD", quote.grand_total, idempotency_key=idem)
            else:
                payment = CardPayment(None, saved_order.order_id, "STRIPE", quote.grand_total, idempotency_key=idem)
            self._orders.save_payment(payment)

            self._uow.enqueue_outbox(
                OutboxCommand(
                    outbox_id=None,
                    command_type="CreatePaymentSession",
                    aggregate_id=saved_order.order_id,
                    idempotency_key=idem,
                    payload_json=json.dumps({"order_id": saved_order.order_id, "method": method}),
                )
            )

            # Clear cart after atomic order placement
            cart.lines = []
            cart.revision += 1
            self._orders.save_cart(cart)

            self._uow.commit()
            return saved_order
        except Exception:
            self._uow.rollback()
            raise

    def expire_unpaid_holds(self, now: datetime | None = None) -> int:
        """BR04: Release expired 15-minute holds and transition unpaid orders to Expired."""
        ref = now or datetime.now(timezone.utc)
        self._uow.begin()
        try:
            expired = self._orders.find_expired_active_reservations(ref)
            touched_orders: set[int] = set()
            skus = sorted({r.sku for r in expired})
            bal_by_sku = {b.sku: b for b in self._orders.lock_balances_sorted(skus)} if skus else {}
            for res in expired:
                res.status = "Expired"
                self._orders.save_reservation(res)
                bal = bal_by_sku.get(res.sku)
                if bal is not None and bal.reserved_qty >= res.qty:
                    bal.release(res.qty)
                    self._orders.save_balance(bal)
                touched_orders.add(res.order_id)
            count = 0
            for ord_id in touched_orders:
                ord_obj = self._orders.find_order_by_id(ord_id)
                if ord_obj and ord_obj.status == OrderStatus.PENDING_PAYMENT:
                    ord_obj.expire()
                    self._orders.save_order(ord_obj)
                    count += 1
            self._uow.commit()
            return count
        except Exception:
            self._uow.rollback()
            raise

    def cancel_order(self, order_id: int, actor_id: int) -> Order:
        """BR06: Cancel PendingPayment or Confirmed order and release active reservations."""
        self._uow.begin()
        try:
            order = self._orders.find_order_by_id(order_id)
            if order is None:
                raise DomainError(f"Order {order_id} not found")
            was_confirmed = order.status == OrderStatus.CONFIRMED
            order.cancel()
            self._orders.save_order(order)

            reservations = self._orders.find_reservations_for_order(order_id)
            balances = self._orders.lock_balances_sorted(sorted({ln.sku_snapshot for ln in order.lines}))
            bal_by_sku = {b.sku: b for b in balances}
            for res in reservations:
                if res.status == "Active":
                    res.status = "Released"
                    self._orders.save_reservation(res)
                    bal = bal_by_sku.get(res.sku)
                    if bal is not None and bal.reserved_qty >= res.qty:
                        bal.release(res.qty)
                        self._orders.save_balance(bal)

            if was_confirmed:
                self._uow.enqueue_outbox(
                    OutboxCommand(
                        outbox_id=None,
                        command_type="RefundCancelledOrder",
                        aggregate_id=order_id,
                        idempotency_key=f"cancel-refund:{order_id}:{actor_id}",
                        payload_json=json.dumps({"order_id": order_id, "amount": str(order.grand_total.amount)}),
                    )
                )
            self._uow.commit()
            return order
        except Exception:
            self._uow.rollback()
            raise
