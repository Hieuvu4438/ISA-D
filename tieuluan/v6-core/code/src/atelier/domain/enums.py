"""L5b Domain Layer — Enumerations matching Core | 02 - Design Class Diagram."""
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
