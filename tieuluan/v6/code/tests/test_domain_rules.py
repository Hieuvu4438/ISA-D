"""Unit Tests for Pure Domain Entities, Value Objects, and Polymorphism (L5b)."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal
import pytest

from atelier.domain.aftersales_ai import Inspection
from atelier.domain.catalogue import ApparelGarment, FashionAccessory, FootwearItem
from atelier.domain.commerce import Order, Voucher
from atelier.domain.enums import OrderStatus, StaffRole
from atelier.domain.exceptions import (
    DomainError,
    InvalidStateTransitionError,
    OutOfStockError,
    ReturnPolicyViolationError,
    VoucherInvalidError,
)
from atelier.domain.identity import Administrator, Customer, StaffMember
from atelier.domain.inventory import InventoryBalance
from atelier.domain.value_objects import Money


def test_money_value_object_arithmetic_and_currency_safety() -> None:
    m1 = Money(Decimal("1500000"), "VND")
    m2 = Money(Decimal("250000"), "VND")
    assert (m1 + m2).amount == Decimal("1750000.00")
    assert (m1 - m2).amount == Decimal("1250000.00")
    assert m2.multiply(3).amount == Decimal("750000.00")
    with pytest.raises(DomainError):
        _ = m1 + Money(Decimal("10"), "USD")


def test_polymorphic_account_and_product_hierarchies() -> None:
    accounts = [
        Customer(1, "c@a.vn", "h"),
        StaffMember(2, "s@a.vn", "h", role=StaffRole.WAREHOUSE),
        Administrator(3, "a@a.vn", "h", clearance_scope="SECURITY"),
    ]
    assert [a.get_role_scope() for a in accounts] == ["CUSTOMER", "STAFF:WAREHOUSE", "ADMIN:SECURITY"]

    products = [
        ApparelGarment(1, 1, None, "coat", "Coat", "Wool"),
        FootwearItem(2, 1, None, "boot", "Boot", "Calfskin", heel_height_cm=4.5),
        FashionAccessory(3, 1, None, "bag", "Bag", "Leather"),
    ]
    guides = [p.describe_care_guide() for p in products]
    assert guides[0].startswith("Apparel")
    assert guides[1].startswith("Footwear")
    assert guides[2].startswith("Accessory")


def test_inventory_balance_invariants() -> None:
    bal = InventoryBalance(warehouse_id=1, sku="SKU-A", on_hand_qty=3, reserved_qty=0)
    bal.reserve(2)
    assert bal.available_qty() == 1
    with pytest.raises(OutOfStockError):
        bal.reserve(2)
    bal.consume(2)
    assert bal.on_hand_qty == 1 and bal.reserved_qty == 0


def test_order_state_machine_blocks_illegal_transitions() -> None:
    order = Order(1, "ATL-001", 1, "req-1", "qhash-1")
    with pytest.raises(InvalidStateTransitionError):
        order.mark_shipped()  # Must be Confirmed -> Packing first
    order.mark_paid()
    assert order.status == OrderStatus.CONFIRMED
    order.start_packing()
    order.mark_shipped()
    order.mark_delivered()
    assert order.status == OrderStatus.DELIVERED


def test_voucher_and_inspection_invariants() -> None:
    now = datetime.now(timezone.utc)
    v = Voucher(1, "VIP20", "PERCENT", Decimal("20"), Money(Decimal("1000000")), max_uses=1, valid_from=now - timedelta(days=1), valid_to=now + timedelta(days=1))
    assert v.compute_discount(Money(Decimal("2000000")), now=now).amount == Decimal("400000.00")
    with pytest.raises(VoucherInvalidError):
        v.compute_discount(Money(Decimal("500000")), now=now)

    with pytest.raises(ReturnPolicyViolationError):
        Inspection(None, 1, 2, received_qty=1, saleable_qty=2)
