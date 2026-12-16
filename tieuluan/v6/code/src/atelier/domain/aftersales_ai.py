"""L5b Domain Layer — Module M5: After-Sales (Return/Inspection/Remedy), Review, AI & Outbox."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone

from atelier.domain.enums import ReturnStatus
from atelier.domain.exceptions import ReturnPolicyViolationError
from atelier.domain.value_objects import Money


@dataclass
class ReturnLine:
    """Single order-line unit claim inside a ReturnRequest."""

    return_line_id: int | None
    return_id: int | None
    order_line_id: int
    requested_qty: int
    unit_ordinal: int = 1
    reason_note: str = ""


@dataclass
class ReturnRequest:
    """Customer post-delivery return/exchange claim (BR09: within 14 days of delivery)."""

    return_id: int | None
    order_id: int
    customer_id: int
    reason_code: str
    status: ReturnStatus = ReturnStatus.REQUESTED
    requested_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    lines: list[ReturnLine] = field(default_factory=list)


@dataclass
class Inspection:
    """Physical warehouse quality inspection separating received vs saleable units (BR10)."""

    inspection_id: int | None
    return_line_id: int
    inspector_id: int
    received_qty: int
    saleable_qty: int
    condition_note: str = ""
    inspected_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self) -> None:
        if self.received_qty < 0 or self.saleable_qty < 0:
            raise ReturnPolicyViolationError("Inspection quantities cannot be negative")
        if self.saleable_qty > self.received_qty:
            raise ReturnPolicyViolationError(
                f"Saleable qty ({self.saleable_qty}) cannot exceed received qty ({self.received_qty})"
            )

    def damaged_qty(self) -> int:
        return self.received_qty - self.saleable_qty


@dataclass
class ReturnRemedy(ABC):
    """Abstract root of ReturnRemedy generalization hierarchy (RefundRemedy | ExchangeRemedy)."""

    remedy_id: int | None
    return_id: int
    operation_key: str
    status: str = "Pending"
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    @abstractmethod
    def remedy_summary(self) -> str:
        """Polymorphic human-readable remedy summary."""


@dataclass
class RefundRemedy(ReturnRemedy):
    """Monetary refund capped by cumulative net paid per unit ordinal (BR12)."""

    refund_amount: Money = field(default_factory=Money.zero)
    payment_id: int = 0
    provider_refund_ref: str = ""

    def remedy_summary(self) -> str:
        return f"Refund {self.refund_amount.amount} {self.refund_amount.currency} via payment#{self.payment_id}"


@dataclass
class ExchangeRemedy(ReturnRemedy):
    """Equal-price SKU replacement reserved atomically from live inventory (BR11)."""

    replacement_variant_id: int = 0
    replacement_sku: str = ""
    replacement_shipment_id: int | None = None

    def remedy_summary(self) -> str:
        return f"Exchange -> SKU {self.replacement_sku} (variant#{self.replacement_variant_id})"


@dataclass
class Review:
    """Verified-buyer fashion review bound to a delivered OrderLine (BR13)."""

    review_id: int | None
    customer_id: int
    product_id: int
    order_line_id: int
    rating: int
    comment: str
    published: bool = True
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self) -> None:
        if not (1 <= self.rating <= 5):
            raise ValueError("Rating must be between 1 and 5")


@dataclass
class PolicyDocument:
    """Published store policy corpus powering grounded RAG advice (BR15)."""

    doc_id: int | None
    slug: str
    title: str
    content: str
    version: int = 1
    published: bool = True


@dataclass
class SearchIndex:
    """Versioned multimodal CLIP vector index metadata (BR14)."""

    index_id: int | None
    index_version: str
    model_name: str
    active: bool = True
    built_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class OutboxCommand:
    """Transactional Outbox record guaranteeing reliable async external dispatch."""

    outbox_id: int | None
    command_type: str
    aggregate_id: int
    idempotency_key: str
    payload_json: str
    status: str = "Pending"  # Pending | Dispatched | Failed
    retry_count: int = 0
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
