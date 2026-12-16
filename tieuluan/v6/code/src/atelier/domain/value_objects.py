"""L5b Domain Layer — Immutable Value Objects (Money, AddressSnapshot)."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

from atelier.domain.exceptions import DomainError


@dataclass(frozen=True)
class Money:
    """<<valueObject>> Immutable monetary value with currency safety."""

    amount: Decimal
    currency: str = "VND"

    def __post_init__(self) -> None:
        amt = self.amount if isinstance(self.amount, Decimal) else Decimal(str(self.amount))
        object.__setattr__(self, "amount", amt.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
        object.__setattr__(self, "currency", self.currency.upper())

    @classmethod
    def zero(cls, currency: str = "VND") -> "Money":
        return cls(Decimal("0.00"), currency)

    def _check_currency(self, other: "Money") -> None:
        if self.currency != other.currency:
            raise DomainError(f"Currency mismatch: {self.currency} vs {other.currency}")

    def add(self, other: "Money") -> "Money":
        self._check_currency(other)
        return Money(self.amount + other.amount, self.currency)

    def subtract(self, other: "Money") -> "Money":
        self._check_currency(other)
        return Money(self.amount - other.amount, self.currency)

    def multiply(self, qty: int) -> "Money":
        if qty < 0:
            raise DomainError("Quantity multiplier cannot be negative")
        return Money(self.amount * Decimal(qty), self.currency)

    def is_negative(self) -> bool:
        return self.amount < Decimal("0.00")

    def __add__(self, other: "Money") -> "Money":
        return self.add(other)

    def __sub__(self, other: "Money") -> "Money":
        return self.subtract(other)

    def __ge__(self, other: "Money") -> bool:
        self._check_currency(other)
        return self.amount >= other.amount

    def __gt__(self, other: "Money") -> bool:
        self._check_currency(other)
        return self.amount > other.amount

    def __le__(self, other: "Money") -> bool:
        self._check_currency(other)
        return self.amount <= other.amount

    def __lt__(self, other: "Money") -> bool:
        self._check_currency(other)
        return self.amount < other.amount


@dataclass(frozen=True)
class AddressSnapshot:
    """Immutable shipping address frozen inside an Order at placement time (3NF snapshot)."""

    snapshot_id: int | None
    order_id: int | None
    recipient_name: str
    phone: str
    street_line: str
    city: str
