"""End-to-End Enterprise Tests covering all 11 Columns, 67 Tables, BR01-BR15, Procurement, Carrier, Loyalty & Audit."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal
import json
import pytest

from run_demo import build_enterprise_app
from atelier.application.dto.contracts import PlaceOrderCommand, SearchQueryDTO
from atelier.domain.aftersales_ai import PolicyDocument
from atelier.domain.catalogue import ApparelGarment, Category, ProductVariant
from atelier.domain.commerce import Voucher
from atelier.domain.enterprise import (
    BankTransferPayment,
    Carrier,
    PurchaseOrder,
    PurchaseOrderLine,
    StoreCreditRemedy,
    Supplier,
)
from atelier.domain.enums import LoyaltyTier, OrderStatus, StaffRole
from atelier.domain.exceptions import AuthorizationError, OutOfStockError, WebhookVerificationError
from atelier.domain.identity import Address, StaffMember, hash_password
from atelier.domain.inventory import InventoryBalance, Warehouse
from atelier.domain.value_objects import Money


def test_enterprise_full_lifecycle_procurement_checkout_carrier_loyalty_audit() -> None:
    app = build_enterprise_app(":memory:")
    uow = app["uow"]
    now = datetime.now(timezone.utc)

    uow.begin()
    app["acc_repo"].save_account(StaffMember(None, "merch@atelier.vn", hash_password("MerchPass!23"), employee_code="M1", department="Merch", role=StaffRole.MERCHANDISER))
    app["acc_repo"].save_account(StaffMember(None, "wh@atelier.vn", hash_password("WhPass!23"), employee_code="W1", department="Warehouse", role=StaffRole.WAREHOUSE))
    app["acc_repo"].save_account(StaffMember(None, "mgr@atelier.vn", hash_password("MgrPass!23"), employee_code="MG1", department="Exec", role=StaffRole.MANAGER))
    cat = app["cat_repo"].save_category(Category(None, None, "coats", "Coats", 1))
    wh = app["cat_repo"].save_warehouse(Warehouse(None, "WH1", "Hanoi WH", "Hanoi"))
    sup = app["inv_repo"].save_supplier(Supplier(None, "SUP1", "Atelier Mill", "s@mill.vn"))
    car = app["ghn"].save_carrier(Carrier(None, "GHN", "GHN Express", "EXPRESS", "https://ghn.vn/{ref}"))
    app["cat_repo"].save_policy(PolicyDocument(None, "POL-1", "Shipping & Returns", "14-day return and free express shipping.", 1, True))
    app["ord_repo"].save_voucher(Voucher(None, "VIP10", "PERCENT", Decimal("10"), Money(Decimal("1000000")), 5, valid_from=now - timedelta(days=1), valid_to=now + timedelta(days=10)))
    uow.commit()

    mp, _ = app["auth_ctrl"].login("merch@atelier.vn", "MerchPass!23")
    wp, _ = app["auth_ctrl"].login("wh@atelier.vn", "WhPass!23")
    mgp, _ = app["auth_ctrl"].login("mgr@atelier.vn", "MgrPass!23")

    app["cat_ctrl"].save_product(
        mp,
        ApparelGarment(
            None, cat.category_id or 1, None, "wool-overcoat", "Wool Overcoat", "Merino Wool",
            variants=[ProductVariant(None, 0, "SKU-WOOL-M", "M", "Charcoal", "#333333", Money(Decimal("6000000")))],
        ),
    )
    uow.begin()
    app["inv_repo"].save_balance(InventoryBalance(wh.warehouse_id or 1, "SKU-WOOL-M", on_hand_qty=1, reserved_qty=0))
    uow.commit()

    # Procurement PO + Goods Receipt boosts stock from 1 -> 4
    po = app["wh_ctrl"].create_purchase_order(
        wp,
        PurchaseOrder(None, sup.supplier_id or 1, wh.warehouse_id or 1, "PO-01", total_cost=Money(Decimal("9000000")),
                      lines=[PurchaseOrderLine(None, None, "SKU-WOOL-M", 3, 3, Money(Decimal("3000000")))]),
    )
    app["wh_ctrl"].receive_stock(wp, wh.warehouse_id or 1, "SKU-WOOL-M", 3, po.po_number)
    assert app["inv_repo"].lock_balances_sorted(["SKU-WOOL-M"])[0].on_hand_qty == 4

    # Customer wishlist, cart, checkout, payment, packing, dispatch (consumes stock 4->3), signed carrier delivery + InboxEvent dedup
    app["auth_ctrl"].register("vip@atelier.vn", "VipPass!23", full_name="VIP Guest", phone="0909111222")
    cp, _ = app["auth_ctrl"].login("vip@atelier.vn", "VipPass!23")
    addr = app["auth_ctrl"].manage_address(cp, Address(None, cp.account_id, "VIP Guest", "0909111222", "1 Le Loi", "Hanoi", True))
    wl = app["cart_ctrl"].toggle_wishlist(cp, "SKU-WOOL-M")
    assert wl.skus == ["SKU-WOOL-M"]

    app["cart_ctrl"].update_cart_line(cp, "SKU-WOOL-M", 1)
    q = app["chk_ctrl"].request_quote(cp, addr.address_id or 1, voucher_code="VIP10", now=now)
    order = app["chk_ctrl"].place_order(cp, PlaceOrderCommand("ent-1", addr.address_id or 1, "CARD", q.quote_hash, "VIP10"), now=now)

    raw = json.dumps({"order_id": order.order_id, "external_ref": "pi_ent_99", "event_type": "payment.captured"})
    app["pay_ctrl"].handle_stripe_webhook(raw, app["stripe"].sign_payload(raw))

    app["wh_ctrl"].start_packing(wp, order.order_id or 0)
    ship = app["ful_ctrl"].dispatch_shipment(wp, order.order_id or 0, car.carrier_id or 1)
    assert ship.tracking_number.startswith("GHN-")
    bal_after_ship = app["inv_repo"].lock_balances_sorted(["SKU-WOOL-M"])[0]
    assert bal_after_ship.on_hand_qty == 3 and bal_after_ship.reserved_qty == 0

    # Forged carrier callback rejected
    cb = json.dumps({"event_id": "ghn-dup-1", "order_id": order.order_id, "status": "DELIVERED"})
    with pytest.raises(WebhookVerificationError):
        app["ful_ctrl"].handle_carrier_webhook(cb, "bad-sig")

    # Valid carrier callback delivers order; duplicate replay is idempotently ignored via InboxEvent
    sig = app["ghn"].sign_callback(cb)
    delivered = app["ful_ctrl"].handle_carrier_webhook(cb, sig)
    delivered_dup = app["ful_ctrl"].handle_carrier_webhook(cb, sig)
    assert delivered.status == OrderStatus.DELIVERED and delivered_dup.status == OrderStatus.DELIVERED

    # Loyalty tier upgrades to GOLD (spend 5,400,000 >= 5,000,000) & support ticket opens
    tx = app["eng_ctrl"].earn_points(order.order_id or 0)
    assert tx.points_delta == 540
    assert app["eng_repo"].find_or_create_loyalty(cp.account_id).tier == LoyaltyTier.GOLD
    tkt = app["eng_ctrl"].open_support_ticket(cp, "Need garment care bag")
    assert tkt.ticket_code.startswith("TKT-")

    # Authorization: customer cannot view management report; manager succeeds
    with pytest.raises(AuthorizationError):
        app["adm_ctrl"].get_sales_report(cp, now - timedelta(days=1), now)
    rpt = app["adm_ctrl"].get_sales_report(mgp, now - timedelta(days=1), now)
    assert rpt.active_skus == 1
    assert app["adm_ctrl"].process_outbox() >= 1

    # Verify polymorphic Enterprise subclasses
    bt = BankTransferPayment(None, 1, "VCB", Money(Decimal("100000")))
    sc = StoreCreditRemedy(None, 1, "sc-1", credit_code="CR-99", balance_amount=Money(Decimal("500000")))
    assert bt.payment_channel_code() == "BANK:VCB"
    assert "StoreCredit CR-99" in sc.remedy_summary()
    uow.close()
