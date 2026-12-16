"""L5b Domain Layer (V6 Enterprise) — Extended Enterprise Entities (M1-M5 + Observability/AI)."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal

from atelier.domain.aftersales_ai import ReturnRemedy
from atelier.domain.enums import LoyaltyTier
from atelier.domain.payment_fulfilment import Payment
from atelier.domain.value_objects import Money


# --- M1 Enterprise Extensions ---
@dataclass
class BodyProfile:
    profile_id: int | None
    customer_id: int
    height_cm: int
    weight_kg: Decimal
    chest_cm: int
    waist_cm: int
    hip_cm: int


@dataclass
class LoyaltyAccount:
    loyalty_id: int | None
    customer_id: int
    tier: LoyaltyTier = LoyaltyTier.SILVER
    points_balance: int = 0
    lifetime_spend: Money = field(default_factory=Money.zero)

    def earn(self, order_total: Money) -> int:
        pts = int(order_total.amount // Decimal("10000"))
        self.points_balance += pts
        self.lifetime_spend = self.lifetime_spend + order_total
        if self.lifetime_spend.amount >= Decimal("50000000"):
            self.tier = LoyaltyTier.ATELIER_PRIVE
        elif self.lifetime_spend.amount >= Decimal("20000000"):
            self.tier = LoyaltyTier.PLATINUM
        elif self.lifetime_spend.amount >= Decimal("5000000"):
            self.tier = LoyaltyTier.GOLD
        return pts


@dataclass
class LoyaltyTransaction:
    tx_id: int | None
    loyalty_id: int
    points_delta: int
    kind: str  # EARN | REDEEM | ADJUST
    reference_code: str
    occurred_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class Wishlist:
    wishlist_id: int | None
    customer_id: int
    title: str = "My Atelier Edit"
    skus: list[str] = field(default_factory=list)
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class Notification:
    notification_id: int | None
    customer_id: int
    operation_key: str
    channel: str  # EMAIL | PUSH | IN_APP
    message: str
    is_read: bool = False
    sent_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class SupportTicket:
    ticket_id: int | None
    customer_id: int
    staff_id: int | None
    ticket_code: str
    category: str
    status: str = "Open"  # Open | InProgress | Resolved | Closed
    subject: str = ""
    resolved_at: datetime | None = None


# --- M2 Enterprise Extensions ---
@dataclass
class ProductMedia:
    media_id: int | None
    product_id: int
    image_url: str
    colour_tag: str
    sort_order: int = 0
    is_primary: bool = False


@dataclass
class Lookbook:
    lookbook_id: int | None
    title: str
    cover_image_url: str
    published: bool = True
    skus: list[str] = field(default_factory=list)


# --- M3 Enterprise Extensions ---
@dataclass
class StockMovement:
    movement_id: int | None
    sku: str
    warehouse_id: int
    actor_id: int
    quantity_delta: int
    damaged_delta: int
    movement_type: str  # RECEIPT | ADJUSTMENT | RETURN_RESTOCK | DISPATCH
    reference_no: str
    occurred_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class Supplier:
    supplier_id: int | None
    code: str
    company_name: str
    contact_email: str
    country: str = "Vietnam"
    active: bool = True


@dataclass
class PurchaseOrderLine:
    po_line_id: int | None
    po_id: int | None
    sku: str
    ordered_qty: int
    received_qty: int = 0
    unit_cost: Money = field(default_factory=Money.zero)


@dataclass
class PurchaseOrder:
    po_id: int | None
    supplier_id: int
    warehouse_id: int
    po_number: str
    status: str = "Draft"  # Draft | Approved | Received
    expected_date: str = ""
    total_cost: Money = field(default_factory=Money.zero)
    lines: list[PurchaseOrderLine] = field(default_factory=list)


# --- M4 Enterprise Extensions ---
@dataclass
class BankTransferPayment(Payment):
    """4th Payment Subclass (VietQR / Bank Transfer)."""

    bank_code: str = "VCB"
    viet_qr_ref: str = ""
    transfer_note: str = ""

    def payment_channel_code(self) -> str:
        return f"BANK:{self.bank_code}"


@dataclass
class Carrier:
    carrier_id: int | None
    code: str
    name: str
    service_level: str
    tracking_url_template: str


# --- M5 Enterprise Extensions ---
@dataclass
class StoreCreditRemedy(ReturnRemedy):
    """3rd ReturnRemedy Subclass (Store Credit voucher balance)."""

    credit_code: str = ""
    balance_amount: Money = field(default_factory=Money.zero)
    expires_at: datetime | None = None

    def remedy_summary(self) -> str:
        return f"StoreCredit {self.credit_code}: {self.balance_amount.amount} {self.balance_amount.currency}"


@dataclass
class RefundAllocation:
    allocation_id: int | None
    remedy_id: int
    order_line_id: int
    unit_ordinal: int
    allocated_amount: Money


@dataclass
class AdviceSession:
    advice_id: int | None
    customer_id: int
    query_text: str
    intent_type: str
    handed_off: bool = False
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class AIFeedback:
    feedback_id: int | None
    customer_id: int
    index_id: int
    feature: str
    helpful: bool
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class ProductEmbedding:
    embedding_id: int | None
    index_id: int
    product_id: int
    dimensions: int = 512
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class EvaluationRun:
    run_id: int | None
    index_id: int
    metric_name: str
    recall_at_k: Decimal
    mrr_score: Decimal
    executed_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class InboxEvent:
    """Durable webhook deduplication log (prevents double-processing provider retries)."""

    inbox_id: int | None
    provider: str
    event_id: str
    status: str = "Received"  # Received | Processed | Ignored
    attempts: int = 1


@dataclass
class AuditEvent:
    """Immutable staff & admin governance audit trail."""

    audit_id: int | None
    actor_id: int
    action: str
    entity_type: str
    reference_id: str
    correlation_id: str
    occurred_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
