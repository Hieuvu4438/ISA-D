"""L5b Domain Layer (V6 Enterprise) — All 6 Enumerations matching V6 | 02 - Design Class Diagram."""
from __future__ import annotations

from enum import Enum


class OrderStatus(str, Enum):
    PENDING_PAYMENT = "PendingPayment"
    CONFIRMED = "Confirmed"
    PACKING = "Packing"
    SHIPPED = "Shipped"
    DELIVERED = "Delivered"
    CANCELLED = "Cancelled"
    EXPIRED = "Expired"
    DELIVERY_FAILED = "DeliveryFailed"


class PaymentStatus(str, Enum):
    INITIATED = "Initiated"
    AUTHORIZED = "Authorized"
    CAPTURED = "Captured"
    FAILED = "Failed"
    REFUNDED = "Refunded"
    PARTIALLY_REFUNDED = "PartiallyRefunded"
    COMPENSATED = "Compensated"


class ReturnStatus(str, Enum):
    REQUESTED = "Requested"
    APPROVED = "Approved"
    REJECTED = "Rejected"
    RECEIVED = "Received"
    INSPECTED = "Inspected"
    COMPLETED = "Completed"


class StaffRole(str, Enum):
    MERCHANDISER = "Merchandiser"
    WAREHOUSE = "Warehouse"
    CUSTOMER_SERVICE = "CustomerService"
    FINANCE = "Finance"
    MANAGER = "Manager"


class ShipmentStatus(str, Enum):
    LABEL_CREATED = "LabelCreated"
    PICKED_UP = "PickedUp"
    IN_TRANSIT = "InTransit"
    OUT_FOR_DELIVERY = "OutForDelivery"
    DELIVERED = "Delivered"
    DELIVERY_FAILED = "DeliveryFailed"
    RETURNED_TO_SENDER = "ReturnedToSender"


class LoyaltyTier(str, Enum):
    SILVER = "Silver"
    GOLD = "Gold"
    PLATINUM = "Platinum"
    ATELIER_PRIVE = "AtelierPrive"
