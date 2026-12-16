"""L5b Domain Layer — Module M1: Identity & Access (Account hierarchy, Address, SessionToken)."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
import hmac

from atelier.domain.enums import StaffRole


def hash_password(raw_password: str, salt: str = "atelier-v6-salt") -> str:
    """Deterministic salted PBKDF2-HMAC-SHA256 hash using Python stdlib only."""
    dk = hashlib.pbkdf2_hmac("sha256", raw_password.encode("utf-8"), salt.encode("utf-8"), 100_000)
    return dk.hex()


@dataclass
class Account(ABC):
    """Abstract root of Account generalization hierarchy (Table-per-Type 3NF)."""

    account_id: int | None
    email: str
    password_hash: str
    active: bool = True
    mfa_enabled: bool = False
    totp_secret: str | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def verify_password(self, raw: str) -> bool:
        return hmac.compare_digest(self.password_hash, hash_password(raw))

    def verify_totp(self, code: str) -> bool:
        if not self.mfa_enabled:
            return True
        if not self.totp_secret:
            return False
        # Deterministic 6-digit TOTP check for reproducible demo & tests
        expected = str(int(hashlib.sha256(self.totp_secret.encode()).hexdigest(), 16) % 1_000_000).zfill(6)
        return hmac.compare_digest(code.strip(), expected)

    @abstractmethod
    def get_role_scope(self) -> str:
        """Polymorphic role/clearance string for Principal construction."""


@dataclass
class Customer(Account):
    """Concrete Customer account owning shipping addresses, cart, and orders."""

    full_name: str = ""
    phone: str = ""
    cart_revision: int = 1
    preferred_fit: str | None = None
    addresses: list["Address"] = field(default_factory=list)

    def bump_cart_revision(self) -> int:
        self.cart_revision += 1
        return self.cart_revision

    def get_role_scope(self) -> str:
        return "CUSTOMER"


@dataclass
class StaffMember(Account):
    """Concrete operational staff account (Merchandiser, Warehouse, CS, Finance, Manager)."""

    employee_code: str = ""
    department: str = ""
    role: StaffRole = StaffRole.CUSTOMER_SERVICE

    def has_permission(self, permission: str) -> bool:
        matrix = {
            StaffRole.MERCHANDISER: {"catalogue:write", "sizechart:write", "voucher:write"},
            StaffRole.WAREHOUSE: {"inventory:write", "order:pack", "shipment:dispatch", "return:inspect"},
            StaffRole.CUSTOMER_SERVICE: {"return:decide", "review:moderate", "order:read"},
            StaffRole.FINANCE: {"refund:commit", "payment:reconcile", "report:read"},
            StaffRole.MANAGER: {"report:read", "catalogue:write", "return:decide", "refund:commit"},
        }
        return permission in matrix.get(self.role, set())

    def get_role_scope(self) -> str:
        return f"STAFF:{self.role.value.upper()}"


@dataclass
class Administrator(Account):
    """Concrete system administrator with elevated security clearance."""

    admin_level: int = 1
    clearance_scope: str = "ALL"

    def can_provision_staff(self) -> bool:
        return self.active and self.admin_level >= 1

    def get_role_scope(self) -> str:
        return f"ADMIN:{self.clearance_scope}"


@dataclass
class Address:
    """Customer saved shipping address."""

    address_id: int | None
    customer_id: int
    recipient_name: str
    phone: str
    street_line: str
    city: str
    is_default: bool = False


@dataclass
class SessionToken:
    """Authenticated session with CSRF protection and MFA verification state."""

    session_id: int | None
    account_id: int
    token_hash: str
    csrf_token: str
    mfa_verified: bool
    expires_at: datetime

    def is_expired(self, now: datetime | None = None) -> bool:
        ref = now or datetime.now(timezone.utc)
        return ref >= self.expires_at
