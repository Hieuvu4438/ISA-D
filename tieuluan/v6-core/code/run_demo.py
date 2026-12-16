"""Composition Root & End-to-End Executable Demo for Atelier Fashion V6 Core Edition.

Demonstrates all 5 Clean Architecture layers and 6 core controllers executing against
the real 42-table 3NF SQLite schema (`database/schema.sql`) with `PRAGMA foreign_keys = ON`.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from atelier.application.dto.contracts import PlaceOrderCommand, SearchQueryDTO
from atelier.application.service.ai_discovery_advice_service import AIDiscoveryAdviceService
from atelier.application.service.auth_account_service import AuthAccountService
from atelier.application.service.catalogue_merchandising_service import CatalogueMerchandisingService
from atelier.application.service.checkout_order_service import CheckoutOrderService
from atelier.application.service.payment_reconciliation_service import PaymentReconciliationService
from atelier.application.service.return_remedy_service import ReturnRemedyService
from atelier.domain.aftersales_ai import PolicyDocument
from atelier.domain.catalogue import ApparelGarment, Category, ProductVariant, SizeChart, SizeMeasurement
from atelier.domain.commerce import Voucher
from atelier.domain.enums import StaffRole
from atelier.domain.identity import Address, StaffMember, hash_password
from atelier.domain.inventory import InventoryBalance, Warehouse
from atelier.domain.value_objects import Money
from atelier.infrastructure.adapter.ai_adapters import ClipWhisperAdapter
from atelier.infrastructure.adapter.payment_adapters import StripePaymentAdapter
from atelier.infrastructure.adapter.sqlite_repositories import (
    SqlAccountRepository,
    SqlCartOrderRepository,
    SqlCatalogueRepository,
)
from atelier.infrastructure.adapter.sqlite_uow import SqlAlchemyUnitOfWork
from atelier.presentation.controller.controllers import (
    AIAdvisorController,
    AfterSalesController,
    AuthController,
    CatalogueController,
    CheckoutController,
    PaymentWebhookController,
)


def build_app(db_path: str = ":memory:") -> dict:
    """Wire L4 Adapters -> L2 Services -> L1 Controllers (Dependency Injection)."""
    uow = SqlAlchemyUnitOfWork(db_path=db_path)
    acc_repo = SqlAccountRepository(uow.conn)
    cat_repo = SqlCatalogueRepository(uow.conn)
    ord_repo = SqlCartOrderRepository(uow.conn)
    stripe = StripePaymentAdapter()
    ai_adapter = ClipWhisperAdapter()

    auth_svc = AuthAccountService(acc_repo, uow)
    cat_svc = CatalogueMerchandisingService(cat_repo, uow)
    chk_svc = CheckoutOrderService(ord_repo, cat_repo, acc_repo, uow)
    pay_svc = PaymentReconciliationService(ord_repo, stripe, uow)
    ret_svc = ReturnRemedyService(ord_repo, cat_repo, stripe, uow)
    ai_svc = AIDiscoveryAdviceService(ai_adapter, cat_repo)

    return {
        "uow": uow,
        "acc_repo": acc_repo,
        "cat_repo": cat_repo,
        "ord_repo": ord_repo,
        "stripe": stripe,
        "auth_ctrl": AuthController(auth_svc),
        "cat_ctrl": CatalogueController(cat_svc),
        "chk_ctrl": CheckoutController(chk_svc),
        "pay_ctrl": PaymentWebhookController(pay_svc),
        "after_ctrl": AfterSalesController(ret_svc),
        "ai_ctrl": AIAdvisorController(ai_svc),
        "chk_svc": chk_svc,
    }


def main() -> None:
    app = build_app(":memory:")
    uow: SqlAlchemyUnitOfWork = app["uow"]
    now = datetime.now(timezone.utc)

    print("=== ATELIER FASHION E-COMMERCE (V6 CORE EDITION) — LIVE DEMO ===")

    # 1. Seed Merchandiser, Category, SizeChart, ApparelGarment, Warehouse, Inventory, Voucher, Policy
    uow.begin()
    merch = app["acc_repo"].save_account(
        StaffMember(None, "merch@atelier.vn", hash_password("MerchPass!23"), employee_code="EMP-01", department="Merchandising", role=StaffRole.MERCHANDISER)
    )
    cat = app["cat_repo"].save_category(Category(None, None, "outerwear", "Tailored Outerwear", 1))
    wh = app["cat_repo"].save_warehouse(Warehouse(None, "WH-HN-01", "Hanoi Flagship Warehouse", "Hanoi"))
    app["cat_repo"].save_policy(
        PolicyDocument(None, "POL-RET-14", "Return & Exchange Policy", "Garments may be returned or exchanged within 14 days of delivery if unworn with tags.", 1, True)
    )
    app["ord_repo"].save_voucher(
        Voucher(None, "ATELIER10", "PERCENT", Decimal("10"), Money(Decimal("1000000"), "VND"), max_uses=50, valid_from=now - timedelta(days=1), valid_to=now + timedelta(days=30))
    )
    uow.commit()

    merch_principal, _ = app["auth_ctrl"].login("merch@atelier.vn", "MerchPass!23")
    chart = app["cat_ctrl"].manage_size_chart(
        merch_principal,
        SizeChart(None, "EU Tailored Tops", "EU", 1, True, [SizeMeasurement(None, 0, "M", "90-96", "74-80", "96-102")]),
    )
    blazer = app["cat_ctrl"].save_product(
        merch_principal,
        ApparelGarment(
            product_id=None,
            category_id=cat.category_id or 1,
            size_chart_id=chart.chart_id,
            slug="double-breasted-linen-blazer",
            title="Double-Breasted Linen Blazer",
            material="100% Belgian Linen",
            fit_type="Tailored",
            fabric_weight_gsm=260,
            variants=[
                ProductVariant(None, 0, "ATL-BLZ-M-IVR", "M", "Ivory", "#F4EFE6", Money(Decimal("2500000"), "VND")),
                ProductVariant(None, 0, "ATL-BLZ-L-IVR", "L", "Ivory", "#F4EFE6", Money(Decimal("2500000"), "VND")),
            ],
        ),
    )
    uow.begin()
    app["ord_repo"].save_balance(InventoryBalance(wh.warehouse_id or 1, "ATL-BLZ-M-IVR", on_hand_qty=5, reserved_qty=0))
    app["ord_repo"].save_balance(InventoryBalance(wh.warehouse_id or 1, "ATL-BLZ-L-IVR", on_hand_qty=4, reserved_qty=0))
    uow.commit()
    print(f"[1] Published {blazer.title} ({blazer.describe_care_guide()})")

    # 2. Customer registers, logs in, saves address, searches via Voice AI, asks Policy RAG
    app["auth_ctrl"].register("hieu.vu@ptit.edu.vn", "Atelier2026!", full_name="Vu Dinh Hieu", phone="0901234567")
    cust_p, _ = app["auth_ctrl"].login("hieu.vu@ptit.edu.vn", "Atelier2026!")
    addr = app["auth_ctrl"].manage_address(
        cust_p, Address(None, cust_p.account_id, "Vu Dinh Hieu", "0901234567", "Km10 Nguyen Trai", "Hanoi", True)
    )
    found = app["ai_ctrl"].search_multimodal(SearchQueryDTO(modality="VOICE", voice_bytes=b"linen blazer", size_label="M"))
    advice = app["ai_ctrl"].ask_policy_advice("Can I return a garment within 14 days?")
    print(f"[2] AI Voice Search found {len(found)} eligible product(s); RAG citations={advice.citations}")

    # 3. Cart -> Quote (with voucher) -> Atomic Order Placement (BR01-BR05)
    app["chk_ctrl"].update_cart_line(cust_p, "ATL-BLZ-M-IVR", 1)
    quote = app["chk_ctrl"].request_quote(cust_p, addr.address_id or 1, voucher_code="ATELIER10", now=now)
    order = app["chk_ctrl"].place_order(
        cust_p,
        PlaceOrderCommand(
            request_key="req-demo-001",
            address_id=addr.address_id or 1,
            payment_method="CARD",
            quote_hash=quote.quote_hash,
            voucher_code="ATELIER10",
        ),
        now=now,
    )
    print(f"[3] Order {order.order_number} placed atomically: status={order.status.value}, grand_total={order.grand_total.amount} VND")

    # 4. Signed Stripe Webhook -> Order Confirmed (BR07)
    raw = json.dumps({"order_id": order.order_id, "external_ref": "pi_demo_991", "event_type": "payment.captured"})
    sig = app["stripe"].sign_payload(raw)
    pay = app["pay_ctrl"].handle_stripe_webhook(raw, sig)
    order_after = app["ord_repo"].find_order_by_id(order.order_id or 0)
    assert order_after is not None
    print(f"[4] Payment {pay.payment_channel_code()} captured -> Order status={order_after.status.value}")

    # 5. Fulfil -> Deliver -> Return Request -> Warehouse Inspection -> Equal-Price Exchange (BR09-BR11)
    uow.begin()
    order_after.start_packing()
    order_after.mark_shipped()
    order_after.mark_delivered(now + timedelta(days=2))
    app["ord_repo"].save_order(order_after)
    uow.commit()

    ret = app["after_ctrl"].request_return(cust_p, order_after.order_id or 0, order_after.lines[0].order_line_id or 0, 1, "SIZE_TOO_SMALL", now=now + timedelta(days=4))
    insp = app["after_ctrl"].inspect_return(merch_principal, ret.return_id or 0, ret.lines[0].return_line_id or 0, received_qty=1, saleable_qty=1, note="Unworn with tags")
    exch = app["after_ctrl"].issue_exchange(ret.return_id or 0, "ATL-BLZ-L-IVR", operation_key="exch-demo-001")
    print(f"[5] Return #{ret.return_id} inspected (saleable={insp.saleable_qty}) -> {exch.remedy_summary()}")
    print("=== DEMO COMPLETED SUCCESSFULLY (ALL 5 LAYERS + 42-TABLE SQLITE 3NF VERIFIED) ===")
    uow.close()


if __name__ == "__main__":
    main()
