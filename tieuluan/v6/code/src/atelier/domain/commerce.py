"""L5b Domain Layer — Module M4: Commerce (Cart, CartLine, Voucher, VoucherRedemption, Order, OrderLine)."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal

from atelier.domain.enums import OrderStatus
from atelier.domain.exceptions import InvalidStateTransitionError, VoucherInvalidError
from atelier.domain.value_objects import AddressSnapshot, Money


@dataclass
class CartLine:
    """Variant line inside a customer's shopping cart."""

    cart_line_id: int | None
    cart_id: int
    variant_id: int
    sku: str
    qty: int
    unit_price: Money

    def line_subtotal(self) -> Money:
        return self.unit_price.multiply(self.qty)


@dataclass
class Cart:
    """Customer shopping cart with optimistic concurrency revision tracking (BR02)."""

    cart_id: int | None
    customer_id: int
    revision: int = 1
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    lines: list[CartLine] = field(default_factory=list)

    def subtotal(self) -> Money:
        total = Money.zero()
        for line in self.lines:
            total = total + line.line_subtotal()
        return total


@dataclass
class Voucher:
    """Promotional voucher with validity window, min spend, and usage cap (BR05)."""

    voucher_id: int | None
    code: str
    discount_type: str  # PERCENT | FIXED
    discount_value: Decimal
    min_order_amount: Money
    max_uses: int
    used_count: int = 0
    valid_from: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    valid_to: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    active: bool = True

    def compute_discount(self, subtotal: Money, now: datetime | None = None) -> Money:
        ref = now or datetime.now(timezone.utc)
        if not self.active:
            raise VoucherInvalidError(f"Voucher {self.code} is inactive")
        if ref < self.valid_from or ref > self.valid_to:
            raise VoucherInvalidError(f"Voucher {self.code} is outside validity window")
        if self.used_count >= self.max_uses:
            raise VoucherInvalidError(f"Voucher {self.code} usage quota exhausted")
        if subtotal < self.min_order_amount:
            raise VoucherInvalidError(
                f"Subtotal {subtotal.amount} below minimum {self.min_order_amount.amount}"
            )
        if self.discount_type.upper() == "PERCENT":
            disc = (subtotal.amount * self.discount_value / Decimal("100"))
        else:
            disc = self.discount_value
        capped = min(disc, subtotal.amount)
        return Money(capped, subtotal.currency)


@dataclass
class VoucherRedemption:
    """Association Class linking Customer x Voucher x Order (prevents duplicate redemption)."""

    redemption_id: int | None
    voucher_id: int
    customer_id: int
    order_id: int
    discount_applied: Money
    redeemed_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class OrderLine:
    """Immutable purchased SKU snapshot inside an Order."""

    order_line_id: int | None
    order_id: int | None
    variant_id: int
    sku_snapshot: str
    title_snapshot: str
    unit_price: Money
    qty: int
    line_discount: Money = field(default_factory=Money.zero)

    def net_line_total(self) -> Money:
        return self.unit_price.multiply(self.qty) - self.line_discount

    def net_unit_paid(self) -> Money:
        if self.qty <= 0:
            return Money.zero(self.unit_price.currency)
        return Money(self.net_line_total().amount / Decimal(self.qty), self.unit_price.currency)


@dataclass
class Order:
    """Aggregate root enforcing Order lifecycle state machine & optimistic locking (BR01-BR08)."""

    order_id: int | None
    order_number: str
    customer_id: int
    request_key: str
    quote_hash: str
    status: OrderStatus = OrderStatus.PENDING_PAYMENT
    subtotal: Money = field(default_factory=Money.zero)
    discount_total: Money = field(default_factory=Money.zero)
    shipping_fee: Money = field(default_factory=Money.zero)
    grand_total: Money = field(default_factory=Money.zero)
    version: int = 1
    placed_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    delivered_at: datetime | None = None
    lines: list[OrderLine] = field(default_factory=list)
    shipping_address: AddressSnapshot | None = None

    def mark_paid(self) -> None:
        if self.status != OrderStatus.PENDING_PAYMENT:
            raise InvalidStateTransitionError(f"Cannot mark_paid from status {self.status.value}")
        self.status = OrderStatus.CONFIRMED
        self.version += 1

    def start_packing(self) -> None:
        if self.status != OrderStatus.CONFIRMED:
            raise InvalidStateTransitionError(f"Cannot start_packing from status {self.status.value}")
        self.status = OrderStatus.PACKING
        self.version += 1

    def mark_shipped(self) -> None:
        if self.status != OrderStatus.PACKING:
            raise InvalidStateTransitionError(f"Cannot mark_shipped from status {self.status.value}")
        self.status = OrderStatus.SHIPPED
        self.version += 1

    def mark_delivered(self, delivered_at: datetime | None = None) -> None:
        if self.status != OrderStatus.SHIPPED:
            raise InvalidStateTransitionError(f"Cannot mark_delivered from status {self.status.value}")
        self.status = OrderStatus.DELIVERED
        self.delivered_at = delivered_at or datetime.now(timezone.utc)
        self.version += 1

    def cancel(self) -> None:
        if self.status not in (OrderStatus.PENDING_PAYMENT, OrderStatus.CONFIRMED):
            raise InvalidStateTransitionError(f"Cannot cancel order in status {self.status.value}")
        self.status = OrderStatus.CANCELLED
        self.version += 1

    def expire(self) -> None:
        if self.status != OrderStatus.PENDING_PAYMENT:
            raise InvalidStateTransitionError(f"Cannot expire order in status {self.status.value}")
        self.status = OrderStatus.EXPIRED
        self.version += 1

    def mark_delivery_failed(self) -> None:
        if self.status != OrderStatus.SHIPPED:
            raise InvalidStateTransitionError(f"Cannot mark_delivery_failed from {self.status.value}")
        self.status = OrderStatus.DELIVERY_FAILED
        self.version += 1
