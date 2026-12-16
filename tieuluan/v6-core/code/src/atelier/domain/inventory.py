"""L5b Domain Layer — Module M3: Inventory & Reservations (Warehouse, InventoryBalance, StockReservation)."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from atelier.domain.exceptions import OutOfStockError


@dataclass
class Warehouse:
    """Physical fulfillment center storing fashion SKU inventory."""

    warehouse_id: int | None
    code: str
    name: str
    city: str
    warehouse_type: str = "Fulfilment"
    is_pickup_point: bool = False


@dataclass
class InventoryBalance:
    """Association Class linking Warehouse x ProductVariant(SKU) (BR03/BR04 atomic stock invariants)."""

    warehouse_id: int
    sku: str
    on_hand_qty: int = 0
    reserved_qty: int = 0
    damaged_qty: int = 0
    reorder_point: int = 5

    def available_qty(self) -> int:
        return self.on_hand_qty - self.reserved_qty

    def reserve(self, qty: int) -> None:
        if qty <= 0:
            raise ValueError("Reserve quantity must be positive")
        if self.available_qty() < qty:
            raise OutOfStockError(
                f"Insufficient available stock for SKU={self.sku}: "
                f"available={self.available_qty()}, requested={qty}"
            )
        self.reserved_qty += qty

    def release(self, qty: int) -> None:
        if qty <= 0 or qty > self.reserved_qty:
            raise ValueError(f"Cannot release {qty} when reserved={self.reserved_qty}")
        self.reserved_qty -= qty

    def consume(self, qty: int) -> None:
        if qty <= 0 or qty > self.reserved_qty or qty > self.on_hand_qty:
            raise ValueError(f"Cannot consume {qty} (on_hand={self.on_hand_qty}, reserved={self.reserved_qty})")
        self.reserved_qty -= qty
        self.on_hand_qty -= qty

    def restock_saleable(self, qty: int) -> None:
        if qty < 0:
            raise ValueError("Restock quantity cannot be negative")
        self.on_hand_qty += qty

    def log_damaged(self, qty: int) -> None:
        if qty < 0:
            raise ValueError("Damaged quantity cannot be negative")
        self.damaged_qty += qty


@dataclass
class StockReservation:
    """Time-boxed (15-minute) atomic inventory hold tied to (OrderID, SKU)."""

    reservation_id: int | None
    order_id: int
    sku: str
    qty: int
    kind: str = "Checkout"  # Checkout | Exchange
    status: str = "Active"  # Active | Consumed | Released | Expired
    operation_key: str = ""
    expires_at: datetime | None = None

    def is_expired(self, now: datetime | None = None) -> bool:
        if self.expires_at is None:
            return False
        ref = now or datetime.now(timezone.utc)
        return self.status == "Active" and ref >= self.expires_at
