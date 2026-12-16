"""L3 Application Port Layer (V6 Enterprise) — 5 Enterprise Ports completing all 11 Ports of V6 | 04."""
from __future__ import annotations

from abc import ABC, abstractmethod

from atelier.domain.aftersales_ai import Inspection, OutboxCommand, ReturnRemedy, ReturnRequest, Review
from atelier.domain.commerce import Order
from atelier.domain.enterprise import (
    AuditEvent,
    InboxEvent,
    LoyaltyAccount,
    LoyaltyTransaction,
    Notification,
    PurchaseOrder,
    RefundAllocation,
    StockMovement,
    SupportTicket,
    Wishlist,
)
from atelier.domain.inventory import InventoryBalance, StockReservation


class IInventoryRepository(ABC):
    """<<interface>> Col 6 Port — Warehouse Inventory, Movements, and Procurement POs."""

    @abstractmethod
    def lock_balances_sorted(self, skus: list[str]) -> list[InventoryBalance]: ...

    @abstractmethod
    def save_balance(self, balance: InventoryBalance) -> InventoryBalance: ...

    @abstractmethod
    def save_reservation(self, res: StockReservation) -> StockReservation: ...

    @abstractmethod
    def record_movement(self, mov: StockMovement) -> StockMovement: ...

    @abstractmethod
    def save_purchase_order(self, po: PurchaseOrder) -> PurchaseOrder: ...


class ICarrierGateway(ABC):
    """<<interface>> Col 7 Port — Shipping Carrier Waybill Registration & Signed Callbacks."""

    @abstractmethod
    def register_shipment(self, order: Order, operation_key: str) -> str: ...

    @abstractmethod
    def verify_callback(self, raw_payload: str, signature: str) -> bool: ...


class IReturnRefundRepository(ABC):
    """<<interface>> Col 8 Port — Return Requests, Inspections, Remedies, and Unit Allocations."""

    @abstractmethod
    def save_return_request(self, req: ReturnRequest) -> ReturnRequest: ...

    @abstractmethod
    def save_inspection(self, insp: Inspection) -> Inspection: ...

    @abstractmethod
    def save_remedy(self, remedy: ReturnRemedy) -> ReturnRemedy: ...

    @abstractmethod
    def save_refund_allocation(self, alloc: RefundAllocation) -> RefundAllocation: ...


class IEngagementRepository(ABC):
    """<<interface>> Col 9 Port — Loyalty, Wishlist, Reviews, and Support Tickets."""

    @abstractmethod
    def find_or_create_loyalty(self, customer_id: int) -> LoyaltyAccount: ...

    @abstractmethod
    def save_loyalty(self, acct: LoyaltyAccount) -> LoyaltyAccount: ...

    @abstractmethod
    def save_loyalty_tx(self, tx: LoyaltyTransaction) -> LoyaltyTransaction: ...

    @abstractmethod
    def toggle_wishlist_sku(self, customer_id: int, sku: str) -> Wishlist: ...

    @abstractmethod
    def save_review(self, rev: Review) -> Review: ...

    @abstractmethod
    def save_support_ticket(self, tkt: SupportTicket) -> SupportTicket: ...


class INotificationAuditPort(ABC):
    """<<interface>> Col 11 Port — Notifications, Immutable Audit Log, Inbox/Outbox Processing."""

    @abstractmethod
    def send_notification(self, notice: Notification) -> Notification: ...

    @abstractmethod
    def append_audit(self, ev: AuditEvent) -> AuditEvent: ...

    @abstractmethod
    def claim_pending_outbox(self, limit: int = 50) -> list[OutboxCommand]: ...

    @abstractmethod
    def record_inbox_event(self, ev: InboxEvent) -> tuple[InboxEvent, bool]: ...
