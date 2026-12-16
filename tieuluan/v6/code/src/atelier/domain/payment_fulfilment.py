"""L5b Domain Layer — Payment Generalization Hierarchy & Shipment Fulfilment."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone

from atelier.domain.enums import PaymentStatus
from atelier.domain.exceptions import InvalidStateTransitionError
from atelier.domain.value_objects import Money


@dataclass
class Payment(ABC):
    """Abstract root of Payment generalization hierarchy (Table-per-Type 3NF)."""

    payment_id: int | None
    order_id: int
    provider: str
    amount: Money
    status: PaymentStatus = PaymentStatus.INITIATED
    external_ref: str = ""
    idempotency_key: str = ""
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def mark_captured(self, external_ref: str) -> None:
        if self.status not in (PaymentStatus.INITIATED, PaymentStatus.AUTHORIZED):
            raise InvalidStateTransitionError(f"Cannot capture payment from {self.status.value}")
        self.external_ref = external_ref
        self.status = PaymentStatus.CAPTURED

    def mark_compensated(self) -> None:
        self.status = PaymentStatus.COMPENSATED

    @abstractmethod
    def payment_channel_code(self) -> str:
        """Polymorphic payment channel identifier."""


@dataclass
class CardPayment(Payment):
    """Hosted credit/debit card payment (Stripe)."""

    card_brand: str = "VISA"
    last4: str = "4242"
    auth_code: str = ""

    def payment_channel_code(self) -> str:
        return f"CARD:{self.card_brand}"


@dataclass
class EWalletPayment(Payment):
    """Vietnamese & regional e-wallet / QR payment (VNPay / MoMo)."""

    wallet_provider: str = "VNPAY"
    qr_reference: str = ""

    def payment_channel_code(self) -> str:
        return f"EWALLET:{self.wallet_provider}"


@dataclass
class CashOnDelivery(Payment):
    """Cash-on-delivery settlement collected by courier."""

    collector_name: str = ""
    collected_at: datetime | None = None

    def payment_channel_code(self) -> str:
        return "COD"


@dataclass
class TrackingEvent:
    """Individual signed carrier milestone event belonging to a Shipment."""

    event_id: int | None
    shipment_id: int
    status_code: str
    location: str
    occurred_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class Shipment:
    """Order parcel dispatch record linked to carrier waybill & tracking events."""

    shipment_id: int | None
    order_id: int
    tracking_number: str
    status: str = "LabelCreated"  # LabelCreated | InTransit | Delivered | ReturnedToSender
    dispatched_at: datetime | None = None
    delivered_at: datetime | None = None
    events: list[TrackingEvent] = field(default_factory=list)
