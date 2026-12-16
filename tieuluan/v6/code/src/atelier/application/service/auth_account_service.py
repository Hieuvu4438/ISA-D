"""L2 Application Service (Column 1) — AuthAccountService (UC02, UC16)."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import secrets

from atelier.application.dto.contracts import Principal
from atelier.application.port.repositories import IAccountRepository, IUnitOfWork
from atelier.domain.exceptions import AuthenticationError, DomainError
from atelier.domain.identity import Address, Customer, SessionToken, hash_password


class AuthAccountService:
    """Handles customer registration, password/MFA authentication, and address book."""

    def __init__(self, accounts: IAccountRepository, uow: IUnitOfWork) -> None:
        self._accounts = accounts
        self._uow = uow

    def register_customer(self, email: str, password: str, full_name: str = "", phone: str = "") -> Customer:
        norm = email.strip().lower()
        if not norm or "@" not in norm:
            raise DomainError("Valid email address is required")
        if len(password) < 8:
            raise DomainError("Password must be at least 8 characters")
        if self._accounts.find_by_email(norm) is not None:
            raise DomainError(f"Email {norm} is already registered")

        self._uow.begin()
        try:
            cust = Customer(
                account_id=None,
                email=norm,
                password_hash=hash_password(password),
                full_name=full_name or norm.split("@")[0],
                phone=phone,
            )
            saved = self._accounts.save_account(cust)
            self._uow.commit()
            assert isinstance(saved, Customer)
            return saved
        except Exception:
            self._uow.rollback()
            raise

    def authenticate(self, email: str, password: str, totp_code: str | None = None) -> tuple[Principal, SessionToken]:
        acc = self._accounts.find_by_email(email.strip().lower())
        if acc is None or not acc.active or not acc.verify_password(password):
            raise AuthenticationError("Invalid email or password")
        if acc.mfa_enabled:
            if not totp_code or not acc.verify_totp(totp_code):
                raise AuthenticationError("Valid MFA TOTP code required")

        self._uow.begin()
        try:
            raw_tok = secrets.token_hex(24)
            session = SessionToken(
                session_id=None,
                account_id=acc.account_id or 0,
                token_hash=hashlib.sha256(raw_tok.encode()).hexdigest(),
                csrf_token=secrets.token_hex(16),
                mfa_verified=acc.mfa_enabled,
                expires_at=datetime.now(timezone.utc) + timedelta(hours=12),
            )
            saved_tok = self._accounts.save_session(session)
            self._uow.commit()
            principal = Principal(
                account_id=acc.account_id or 0,
                email=acc.email,
                role_scope=acc.get_role_scope(),
                mfa_verified=saved_tok.mfa_verified,
            )
            return principal, saved_tok
        except Exception:
            self._uow.rollback()
            raise

    def verify_mfa_totp(self, account_id: int, code: str) -> bool:
        acc = self._accounts.find_by_id(account_id)
        if acc is None:
            raise AuthenticationError("Account not found")
        return acc.verify_totp(code)

    def save_address(self, customer_id: int, addr: Address) -> Address:
        self._uow.begin()
        try:
            owned = Address(
                address_id=addr.address_id,
                customer_id=customer_id,
                recipient_name=addr.recipient_name,
                phone=addr.phone,
                street_line=addr.street_line,
                city=addr.city,
                is_default=addr.is_default,
            )
            saved = self._accounts.save_address(owned)
            self._uow.commit()
            return saved
        except Exception:
            self._uow.rollback()
            raise
