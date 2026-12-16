"""L5a Application DTO Layer — Immutable request/response contracts (no persistence or HTTP coupling)."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from atelier.domain.value_objects import Money


@dataclass(frozen=True)
class Principal:
    """Authenticated caller identity passed from L1 Controllers into L2 Services."""

    account_id: int
    email: str
    role_scope: str
    mfa_verified: bool = False


@dataclass(frozen=True)
class CheckoutQuoteDTO:
    """Server-computed checkout pricing snapshot with cryptographic quote_hash (BR02)."""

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
    """Idempotent order-placement command carrying explicit customer quote consent (BR01/BR02)."""

    request_key: str
    address_id: int
    payment_method: str  # CARD | EWALLET | COD
    quote_hash: str
    voucher_code: str | None = None


@dataclass(frozen=True)
class SearchQueryDTO:
    """Multimodal fashion discovery query (TEXT | VOICE | IMAGE)."""

    modality: str = "TEXT"
    text_query: str = ""
    category_slug: str | None = None
    size_label: str | None = None
    voice_bytes: bytes | None = None
    image_bytes: bytes | None = None
    limit: int = 10


@dataclass(frozen=True)
class AdviceResponseDTO:
    """Grounded RAG policy answer with mandatory citations & human handoff flag (BR15)."""

    answer: str
    citations: list[str] = field(default_factory=list)
    handoff_required: bool = False
