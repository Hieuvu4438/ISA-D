"""L5a Application DTO Layer (V6 Enterprise) — All 8 DTOs matching V6 | 04 - Layered Architecture Diagram."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from atelier.domain.value_objects import Money


@dataclass(frozen=True)
class Principal:
    account_id: int
    email: str
    role_scope: str
    mfa_verified: bool = False


@dataclass(frozen=True)
class CheckoutQuoteDTO:
    customer_id: int
    address_id: int
    cart_revision: int
    subtotal: Money
    discount_total: Money
    shipping_fee: Money
    grand_total: Money
    voucher_code: str | None
    quote_hash: str
    expires_at: datetime


@dataclass(frozen=True)
class PlaceOrderCommand:
    request_key: str
    address_id: int
    payment_method: str  # CARD | EWALLET | COD | BANK_TRANSFER
    quote_hash: str
    voucher_code: str | None = None


@dataclass(frozen=True)
class PaymentWebhookDTO:
    provider: str
    event_id: str
    order_id: int
    external_ref: str
    event_type: str
    signature: str


@dataclass(frozen=True)
class ReturnInspectionDTO:
    return_id: int
    return_line_id: int
    inspector_id: int
    received_qty: int
    saleable_qty: int
    condition_note: str = ""


@dataclass(frozen=True)
class SearchQueryDTO:
    modality: str = "TEXT"
    text_query: str = ""
    category_slug: str | None = None
    size_label: str | None = None
    voice_bytes: bytes | None = None
    image_bytes: bytes | None = None
    limit: int = 10


@dataclass(frozen=True)
class AdviceResponseDTO:
    answer: str
    citations: list[str] = field(default_factory=list)
    handoff_required: bool = False


@dataclass(frozen=True)
class SalesReportDTO:
    period_start: datetime
    period_end: datetime
    total_orders: int
    confirmed_revenue: Money
    total_refunded: Money
    active_skus: int
