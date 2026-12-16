"""L5b Domain Layer — Explicit domain & business-rule exception hierarchy."""
from __future__ import annotations


class DomainError(Exception):
    """Base exception for invariant violations in the Atelier domain."""


class AuthenticationError(DomainError):
    """Raised on invalid credentials, inactive account, or missing MFA."""


class AuthorizationError(DomainError):
    """Raised when a Principal lacks required role/clearance for an operation."""


class StaleQuoteError(DomainError):
    """BR02: Checkout quote hash mismatch or cart revision drift (HTTP 409)."""


class OutOfStockError(DomainError):
    """BR03: Requested SKU quantity exceeds available stock (HTTP 409)."""


class VoucherInvalidError(DomainError):
    """BR05: Voucher expired, exhausted, below minimum spend, or already redeemed."""


class InvalidStateTransitionError(DomainError):
    """BR06/BR07: Illegal lifecycle state transition on Order, Payment, or Return."""


class ReturnPolicyViolationError(DomainError):
    """BR09-BR13: Return window expired, invalid inspection, or unequal exchange."""


class WebhookVerificationError(DomainError):
    """BR07: Payment or carrier callback failed HMAC/signature verification."""
