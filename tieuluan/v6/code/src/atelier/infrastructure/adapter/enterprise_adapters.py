"""L4 Infrastructure Adapters (V6 Enterprise) — 5 Concrete SQLite & Carrier Adapters for all 67 tables."""
from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import hmac
import sqlite3

from atelier.application.port.enterprise_ports import (
    ICarrierGateway,
    IEngagementRepository,
    IInventoryRepository,
    INotificationAuditPort,
    IReturnRefundRepository,
)
from atelier.domain.aftersales_ai import Inspection, OutboxCommand, ReturnRemedy, ReturnRequest, Review
from atelier.domain.commerce import Order
from atelier.domain.enterprise import (
    AuditEvent,
    Carrier,
    InboxEvent,
    LoyaltyAccount,
    LoyaltyTransaction,
    Notification,
    PurchaseOrder,
    RefundAllocation,
    StockMovement,
    StoreCreditRemedy,
    Supplier,
    SupportTicket,
    Wishlist,
)
from atelier.domain.enums import LoyaltyTier
from atelier.domain.inventory import InventoryBalance, StockReservation
from atelier.domain.value_objects import Money
from atelier.infrastructure.adapter.sqlite_repositories import SqlCartOrderRepository


class SqlInventoryRepository(IInventoryRepository):
    """Col 6 Adapter — SQLite Inventory, StockMovement, Supplier, and PurchaseOrder persistence."""

    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn
        self._base = SqlCartOrderRepository(conn)

    def save_supplier(self, sup: Supplier) -> Supplier:
        cur = self._conn.execute(
            "INSERT INTO Supplier (Code, CompanyName, ContactEmail, Country, Active) VALUES (?, ?, ?, ?, ?)",
            (sup.code, sup.company_name, sup.contact_email, sup.country, int(sup.active)),
        )
        sup.supplier_id = cur.lastrowid
        return sup

    def lock_balances_sorted(self, skus: list[str]) -> list[InventoryBalance]:
        return self._base.lock_balances_sorted(skus)

    def save_balance(self, balance: InventoryBalance) -> InventoryBalance:
        return self._base.save_balance(balance)

    def save_reservation(self, res: StockReservation) -> StockReservation:
        return self._base.save_reservation(res)

    def record_movement(self, mov: StockMovement) -> StockMovement:
        cur = self._conn.execute(
            """
            INSERT INTO StockMovement (SKU, WarehouseID, ActorID, QuantityDelta, DamagedDelta, MovementType, ReferenceNo, OccurredAt)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (mov.sku, mov.warehouse_id, mov.actor_id, mov.quantity_delta, mov.damaged_delta, mov.movement_type, mov.reference_no, mov.occurred_at.isoformat()),
        )
        mov.movement_id = cur.lastrowid
        return mov

    def save_purchase_order(self, po: PurchaseOrder) -> PurchaseOrder:
        cur = self._conn.execute(
            """
            INSERT INTO PurchaseOrder (SupplierID, WarehouseID, PoNumber, Status, ExpectedDate, TotalCost)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (po.supplier_id, po.warehouse_id, po.po_number, po.status, po.expected_date or datetime.now(timezone.utc).date().isoformat(), int(po.total_cost.amount)),
        )
        po.po_id = cur.lastrowid
        for ln in po.lines:
            ln.po_id = po.po_id
            lc = self._conn.execute(
                "INSERT INTO PurchaseOrderLine (PoID, SKU, OrderedQty, ReceivedQty, UnitCost) VALUES (?, ?, ?, ?, ?)",
                (po.po_id, ln.sku, ln.ordered_qty, ln.received_qty, int(ln.unit_cost.amount)),
            )
            ln.po_line_id = lc.lastrowid
        return po


class GhnCarrierAdapter(ICarrierGateway):
    """Col 7 Adapter — GHN Express Carrier gateway with HMAC-SHA256 callback signature verification."""

    def __init__(self, conn: sqlite3.Connection, webhook_secret: str = "ghn_atelier_v6_secret") -> None:
        self._conn = conn
        self._secret = webhook_secret

    def save_carrier(self, carrier: Carrier) -> Carrier:
        cur = self._conn.execute(
            "INSERT INTO Carrier (Code, Name, ServiceLevel, TrackingUrlTemplate) VALUES (?, ?, ?, ?)",
            (carrier.code, carrier.name, carrier.service_level, carrier.tracking_url_template),
        )
        carrier.carrier_id = cur.lastrowid
        return carrier

    def sign_callback(self, raw_payload: str) -> str:
        return hmac.new(self._secret.encode("utf-8"), raw_payload.encode("utf-8"), hashlib.sha256).hexdigest()

    def register_shipment(self, order: Order, operation_key: str) -> str:
        return f"GHN-{order.order_number}"

    def verify_callback(self, raw_payload: str, signature: str) -> bool:
        return hmac.compare_digest(self.sign_callback(raw_payload), signature)


class SqlReturnRefundRepository(IReturnRefundRepository):
    """Col 8 Adapter — SQLite Returns, Inspections, Remedies (incl. StoreCredit), and RefundAllocations."""

    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn
        self._base = SqlCartOrderRepository(conn)

    def save_return_request(self, req: ReturnRequest) -> ReturnRequest:
        return self._base.save_return_request(req)

    def save_inspection(self, insp: Inspection) -> Inspection:
        return self._base.save_inspection(insp)

    def save_remedy(self, remedy: ReturnRemedy) -> ReturnRemedy:
        saved = self._base.save_remedy(remedy)
        if isinstance(remedy, StoreCreditRemedy):
            self._conn.execute(
                "INSERT INTO StoreCreditRemedy (RemedyID, CreditCode, BalanceAmount, ExpiresAt) VALUES (?, ?, ?, ?)",
                (saved.remedy_id, remedy.credit_code, int(remedy.balance_amount.amount), (remedy.expires_at or datetime.now(timezone.utc)).isoformat()),
            )
        return saved

    def save_refund_allocation(self, alloc: RefundAllocation) -> RefundAllocation:
        cur = self._conn.execute(
            "INSERT INTO RefundAllocation (RemedyID, OrderLineID, UnitOrdinal, AllocatedAmount) VALUES (?, ?, ?, ?)",
            (alloc.remedy_id, alloc.order_line_id, alloc.unit_ordinal, int(alloc.allocated_amount.amount)),
        )
        alloc.allocation_id = cur.lastrowid
        return alloc


class SqlEngagementRepository(IEngagementRepository):
    """Col 9 Adapter — SQLite LoyaltyAccount, LoyaltyTransaction, Wishlist, Review, and SupportTicket."""

    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn
        self._base = SqlCartOrderRepository(conn)

    def find_or_create_loyalty(self, customer_id: int) -> LoyaltyAccount:
        r = self._conn.execute("SELECT * FROM LoyaltyAccount WHERE CustomerID=?", (customer_id,)).fetchone()
        if r:
            return LoyaltyAccount(
                loyalty_id=r["LoyaltyID"],
                customer_id=customer_id,
                tier=LoyaltyTier(r["Tier"]),
                points_balance=r["PointsBalance"],
                lifetime_spend=Money(Decimal(str(r["LifetimeSpend"])), "VND"),
            )
        cur = self._conn.execute(
            "INSERT INTO LoyaltyAccount (CustomerID, Tier, PointsBalance, LifetimeSpend) VALUES (?, ?, 0, 0)",
            (customer_id, LoyaltyTier.SILVER.value),
        )
        return LoyaltyAccount(cur.lastrowid, customer_id, LoyaltyTier.SILVER, 0, Money.zero("VND"))

    def save_loyalty(self, acct: LoyaltyAccount) -> LoyaltyAccount:
        self._conn.execute(
            "UPDATE LoyaltyAccount SET Tier=?, PointsBalance=?, LifetimeSpend=? WHERE LoyaltyID=?",
            (acct.tier.value, acct.points_balance, int(acct.lifetime_spend.amount), acct.loyalty_id),
        )
        return acct

    def save_loyalty_tx(self, tx: LoyaltyTransaction) -> LoyaltyTransaction:
        cur = self._conn.execute(
            "INSERT INTO LoyaltyTransaction (LoyaltyID, PointsDelta, Kind, ReferenceCode, OccurredAt) VALUES (?, ?, ?, ?, ?)",
            (tx.loyalty_id, tx.points_delta, tx.kind, tx.reference_code, tx.occurred_at.isoformat()),
        )
        tx.tx_id = cur.lastrowid
        return tx

    def toggle_wishlist_sku(self, customer_id: int, sku: str) -> Wishlist:
        now_iso = datetime.now(timezone.utc).isoformat()
        r = self._conn.execute("SELECT * FROM Wishlist WHERE CustomerID=?", (customer_id,)).fetchone()
        if not r:
            cur = self._conn.execute(
                "INSERT INTO Wishlist (CustomerID, Title, UpdatedAt) VALUES (?, 'My Atelier Edit', ?)",
                (customer_id, now_iso),
            )
            wid = cur.lastrowid
        else:
            wid = r["WishlistID"]
        exists = self._conn.execute("SELECT 1 FROM WishlistItem WHERE WishlistID=? AND SKU=?", (wid, sku)).fetchone()
        if exists:
            self._conn.execute("DELETE FROM WishlistItem WHERE WishlistID=? AND SKU=?", (wid, sku))
        else:
            self._conn.execute("INSERT INTO WishlistItem (WishlistID, SKU, AddedAt) VALUES (?, ?, ?)", (wid, sku, now_iso))
        skus = [x["SKU"] for x in self._conn.execute("SELECT SKU FROM WishlistItem WHERE WishlistID=? ORDER BY SKU", (wid,)).fetchall()]
        return Wishlist(wid, customer_id, "My Atelier Edit", skus)

    def save_review(self, rev: Review) -> Review:
        return self._base.save_review(rev)

    def save_support_ticket(self, tkt: SupportTicket) -> SupportTicket:
        cur = self._conn.execute(
            """
            INSERT INTO SupportTicket (CustomerID, StaffID, TicketCode, Category, Status, Subject, ResolvedAt)
            VALUES (?, ?, ?, ?, ?, ?, NULL)
            """,
            (tkt.customer_id, tkt.staff_id, tkt.ticket_code, tkt.category, tkt.status, tkt.subject),
        )
        tkt.ticket_id = cur.lastrowid
        return tkt


class SqlNotificationAuditAdapter(INotificationAuditPort):
    """Col 11 Adapter — SQLite Notification, AuditEvent, InboxEvent deduplication, and Outbox claiming."""

    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def send_notification(self, notice: Notification) -> Notification:
        cur = self._conn.execute(
            """
            INSERT INTO Notification (CustomerID, OperationKey, Channel, Message, IsRead, SentAt)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (notice.customer_id, notice.operation_key, notice.channel, notice.message, int(notice.is_read), notice.sent_at.isoformat()),
        )
        notice.notification_id = cur.lastrowid
        return notice

    def append_audit(self, ev: AuditEvent) -> AuditEvent:
        cur = self._conn.execute(
            """
            INSERT INTO AuditEvent (ActorID, Action, EntityType, ReferenceID, CorrelationID, OccurredAt)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (ev.actor_id, ev.action, ev.entity_type, ev.reference_id, ev.correlation_id, ev.occurred_at.isoformat()),
        )
        ev.audit_id = cur.lastrowid
        return ev

    def claim_pending_outbox(self, limit: int = 50) -> list[OutboxCommand]:
        rows = self._conn.execute(
            "SELECT * FROM OutboxCommand WHERE Status='Pending' ORDER BY OutboxID LIMIT ?",
            (limit,),
        ).fetchall()
        claimed: list[OutboxCommand] = []
        for r in rows:
            self._conn.execute(
                "UPDATE OutboxCommand SET Status='Dispatched', Attempts=Attempts+1 WHERE OutboxID=?",
                (r["OutboxID"],),
            )
            claimed.append(
                OutboxCommand(r["OutboxID"], r["CommandKind"], 0, r["OperationKey"], "{}", "Dispatched", r["Attempts"] + 1)
            )
        return claimed

    def record_inbox_event(self, ev: InboxEvent) -> tuple[InboxEvent, bool]:
        existing = self._conn.execute(
            "SELECT * FROM InboxEvent WHERE Provider=? AND EventID=?",
            (ev.provider, ev.event_id),
        ).fetchone()
        if existing:
            ev.inbox_id = existing["InboxID"]
            return ev, False
        cur = self._conn.execute(
            "INSERT INTO InboxEvent (Provider, EventID, Status, Attempts) VALUES (?, ?, ?, ?)",
            (ev.provider, ev.event_id, ev.status, ev.attempts),
        )
        ev.inbox_id = cur.lastrowid
        return ev, True
