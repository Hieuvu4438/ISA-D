"""End-to-End Integration Tests across all 5 Layers + 42-Table SQLite Database covering BR01-BR15."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal
import json
import pytest

from run_demo import build_app
from atelier.application.dto.contracts import PlaceOrderCommand, SearchQueryDTO
from atelier.domain.aftersales_ai import PolicyDocument
from atelier.domain.catalogue import ApparelGarment, Category, ProductVariant
from atelier.domain.commerce import Voucher
from atelier.domain.enums import OrderStatus, PaymentStatus, StaffRole
from atelier.domain.exceptions import (
    OutOfStockError,
    ReturnPolicyViolationError,
    StaleQuoteError,
    WebhookVerificationError,
)
from atelier.domain.identity import Address, StaffMember, hash_password
from atelier.domain.inventory import InventoryBalance, Warehouse
from atelier.domain.value_objects import Money


def _seed_store(app: dict, now: datetime) -> tuple:
    uow = app["uow"]
    uow.begin()
    app["acc_repo"].save_account(
        StaffMember(None, "merch@atelier.vn", hash_password("MerchPass!23"), employee_code="E1", department="Merch", role=StaffRole.MERCHANDISER)
    )
    cat = app["cat_repo"].save_category(Category(None, None, "dresses", "Dresses", 1))
    wh = app["cat_repo"].save_warehouse(Warehouse(None, "WH1", "Central WH", "Hanoi"))
    app["cat_repo"].save_policy(
        PolicyDocument(None, "POL-01", "14-Day Return Policy", "Items can be returned within 14 days of delivery.", 1, True)
    )
    app["ord_repo"].save_voucher(
        Voucher(None, "SAVE100K", "FIXED", Decimal("100000"), Money(Decimal("500000")), max_uses=10, valid_from=now - timedelta(days=1), valid_to=now + timedelta(days=10))
    )
    uow.commit()

    mp, _ = app["auth_ctrl"].login("merch@atelier.vn", "MerchPass!23")
    app["cat_ctrl"].save_product(
        mp,
        ApparelGarment(
            None, cat.category_id or 1, None, "silk-midi-dress", "Silk Midi Dress", "Mulberry Silk",
            variants=[
                ProductVariant(None, 0, "SKU-SILK-S", "S", "Champagne", "#F5E6CC", Money(Decimal("1800000"))),
                ProductVariant(None, 0, "SKU-SILK-M", "M", "Champagne", "#F5E6CC", Money(Decimal("1800000"))),
                ProductVariant(None, 0, "SKU-SILK-VIP", "L", "Gold", "#D4AF37", Money(Decimal("2400000"))),
            ],
        ),
    )
    uow.begin()
    app["ord_repo"].save_balance(InventoryBalance(wh.warehouse_id or 1, "SKU-SILK-S", on_hand_qty=2, reserved_qty=0))
    app["ord_repo"].save_balance(InventoryBalance(wh.warehouse_id or 1, "SKU-SILK-M", on_hand_qty=3, reserved_qty=0))
    app["ord_repo"].save_balance(InventoryBalance(wh.warehouse_id or 1, "SKU-SILK-VIP", on_hand_qty=3, reserved_qty=0))
    uow.commit()

    app["auth_ctrl"].register("buyer@atelier.vn", "BuyerPass!23", full_name="Minh Anh", phone="0912345678")
    cp, _ = app["auth_ctrl"].login("buyer@atelier.vn", "BuyerPass!23")
    addr = app["auth_ctrl"].manage_address(cp, Address(None, cp.account_id, "Minh Anh", "0912345678", "12 Tran Hung Dao", "Hanoi", True))
    return mp, cp, addr


def test_br01_idempotency_br02_stale_quote_and_br03_oversell_protection() -> None:
    app = build_app(":memory:")
    now = datetime.now(timezone.utc)
    _, cp, addr = _seed_store(app, now)

    app["chk_ctrl"].update_cart_line(cp, "SKU-SILK-S", 2)
    quote = app["chk_ctrl"].request_quote(cp, addr.address_id or 1, voucher_code="SAVE100K", now=now)

    # BR02: Mutate cart after quote -> stale quote hash rejected
    app["chk_ctrl"].update_cart_line(cp, "SKU-SILK-S", 1)
    with pytest.raises(StaleQuoteError):
        app["chk_ctrl"].place_order(cp, PlaceOrderCommand("rk-stale", addr.address_id or 1, "CARD", quote.quote_hash, "SAVE100K"), now=now)

    # Valid fresh quote -> places order + BR01 idempotent replay returns same order
    q2 = app["chk_ctrl"].request_quote(cp, addr.address_id or 1, voucher_code="SAVE100K", now=now)
    o1 = app["chk_ctrl"].place_order(cp, PlaceOrderCommand("rk-1", addr.address_id or 1, "CARD", q2.quote_hash, "SAVE100K"), now=now)
    o2 = app["chk_ctrl"].place_order(cp, PlaceOrderCommand("rk-1", addr.address_id or 1, "CARD", q2.quote_hash, "SAVE100K"), now=now)
    assert o1.order_id == o2.order_id

    # BR03: Trying to buy 2 more when only 1 left rolls back atomically with OutOfStockError
    app["chk_ctrl"].update_cart_line(cp, "SKU-SILK-S", 2)
    q3 = app["chk_ctrl"].request_quote(cp, addr.address_id or 1, now=now)
    with pytest.raises(OutOfStockError):
        app["chk_ctrl"].place_order(cp, PlaceOrderCommand("rk-oversell", addr.address_id or 1, "CARD", q3.quote_hash), now=now)
    app["uow"].close()


def test_br04_hold_expiry_and_br08_late_payment_compensation() -> None:
    app = build_app(":memory:")
    now = datetime.now(timezone.utc)
    _, cp, addr = _seed_store(app, now)

    app["chk_ctrl"].update_cart_line(cp, "SKU-SILK-S", 1)
    q = app["chk_ctrl"].request_quote(cp, addr.address_id or 1, now=now)
    order = app["chk_ctrl"].place_order(cp, PlaceOrderCommand("rk-exp", addr.address_id or 1, "CARD", q.quote_hash), now=now)

    # Expire after 16 minutes -> hold released, order moves to Expired
    expired_count = app["chk_svc"].expire_unpaid_holds(now=now + timedelta(minutes=16))
    assert expired_count == 1
    assert app["ord_repo"].find_order_by_id(order.order_id or 0).status == OrderStatus.EXPIRED
    assert app["ord_repo"].lock_balances_sorted(["SKU-SILK-S"])[0].available_qty() == 2

    # BR07: Invalid webhook signature rejected
    raw = json.dumps({"order_id": order.order_id, "external_ref": "pi_late_1", "event_type": "payment.captured"})
    with pytest.raises(WebhookVerificationError):
        app["pay_ctrl"].handle_stripe_webhook(raw, "forged-sig")

    # BR08: Valid late capture on Expired order MUST NOT revive order; enqueues compensating refund!
    sig = app["stripe"].sign_payload(raw)
    pay = app["pay_ctrl"].handle_stripe_webhook(raw, sig)
    assert pay.status == PaymentStatus.COMPENSATED
    assert app["ord_repo"].find_order_by_id(order.order_id or 0).status == OrderStatus.EXPIRED
    outbox_kinds = [c.command_type for c in app["uow"].list_outbox()]
    assert "CompensateLateCaptureRefund" in outbox_kinds
    app["uow"].close()


def test_br09_to_br15_returns_inspection_exchange_refund_cap_reviews_and_ai_rag() -> None:
    app = build_app(":memory:")
    now = datetime.now(timezone.utc)
    mp, cp, addr = _seed_store(app, now)

    app["chk_ctrl"].update_cart_line(cp, "SKU-SILK-S", 1)
    q = app["chk_ctrl"].request_quote(cp, addr.address_id or 1, voucher_code="SAVE100K", now=now)
    order = app["chk_ctrl"].place_order(cp, PlaceOrderCommand("rk-ret", addr.address_id or 1, "CARD", q.quote_hash, "SAVE100K"), now=now)

    # Confirm & deliver
    raw = json.dumps({"order_id": order.order_id, "external_ref": "pi_ok_1", "event_type": "payment.captured"})
    app["pay_ctrl"].handle_stripe_webhook(raw, app["stripe"].sign_payload(raw))
    ord_db = app["ord_repo"].find_order_by_id(order.order_id or 0)
    app["uow"].begin()
    ord_db.start_packing()
    ord_db.mark_shipped()
    ord_db.mark_delivered(now + timedelta(days=1))
    app["ord_repo"].save_order(ord_db)
    app["uow"].commit()

    # BR09: Return after 15 days rejected
    with pytest.raises(ReturnPolicyViolationError):
        app["after_ctrl"].request_return(cp, ord_db.order_id or 0, ord_db.lines[0].order_line_id or 0, 1, "LATE", now=now + timedelta(days=20))

    # Valid return + inspection (saleable=1 restores stock)
    ret = app["after_ctrl"].request_return(cp, ord_db.order_id or 0, ord_db.lines[0].order_line_id or 0, 1, "FIT", now=now + timedelta(days=3))
    app["after_ctrl"].inspect_return(mp, ret.return_id or 0, ret.lines[0].return_line_id or 0, received_qty=1, saleable_qty=1)

    # BR11: Unequal price exchange rejected
    with pytest.raises(ReturnPolicyViolationError):
        app["after_ctrl"].issue_exchange(ret.return_id or 0, "SKU-SILK-VIP", "exch-unequal")

    # BR12: Refund exceeding net paid (1,800,000 - 100,000 = 1,700,000) rejected; exact net paid succeeds
    with pytest.raises(ReturnPolicyViolationError):
        app["after_ctrl"].issue_refund(ret.return_id or 0, Money(Decimal("1800000")), "ref-over")
    refund = app["after_ctrl"].issue_refund(ret.return_id or 0, Money(Decimal("1700000")), "ref-exact")
    assert refund.provider_refund_ref == "re_stripe_ref-exact"

    # BR13: Verified review succeeds on Delivered order
    rev = app["after_ctrl"].submit_review(cp, ord_db.order_id or 0, ord_db.lines[0].order_line_id or 0, 5, "Exquisite silk drape!")
    assert rev.review_id is not None

    # BR14 & BR15: AI Voice search returns eligible product; RAG cites policy or hands off
    res = app["ai_ctrl"].search_multimodal(SearchQueryDTO(modality="VOICE", voice_bytes=b"silk dress", size_label="M"))
    assert len(res) == 1 and res[0].slug == "silk-midi-dress"
    grounded = app["ai_ctrl"].ask_policy_advice("What is the 14 days return policy?")
    assert not grounded.handoff_required and len(grounded.citations) == 1
    unmatched = app["ai_ctrl"].ask_policy_advice("Can I pay with Bitcoin cryptocurrency?")
    assert unmatched.handoff_required and not unmatched.citations
    app["uow"].close()
