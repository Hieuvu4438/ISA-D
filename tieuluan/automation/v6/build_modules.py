"""
Build Modular Subsystem Diagrams (5 Modules x 4 Views = 20 Diagrams)
Derived 100% from the Single Source of Truth (domain_spec, build_01..04)
using Visual Paradigm's native default colors (blue UML, orange ERD).

Modules:
  M1: Identity, Access, CRM & Loyalty
  M2: Catalogue, Merchandising & Sizing
  M3: Inventory, Multi-Warehouse & Procurement
  M4: Cart, Checkout, Payment & Fulfilment
  M5: After-Sales, Reverse Logistics, Reviews & AI Advisory
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict, List, Set, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vp_engine as vp
import domain_spec as spec
import build_01_analysis as b1
import build_02_design as b2
import build_03_erd as b3
import build_04_layers as b4


# ===========================================================================
# MODULE DEFINITIONS (Hand-tuned clean grids per module for near-zero crossings!)
# ===========================================================================
MODULES = [
    {
        "id": "m1",
        "slug": "identity",
        "title": "M1 - Identity, Access, CRM & Loyalty",
        "analysis_grid": {
            "Account":            (0, 1),
            "StaffRole":          (0, 3),
            "Administrator":      (1, 0),
            "StaffMember":        (1, 1),
            "Customer":           (1, 2),
            "LoyaltyTier":        (1, 3),
            "SupportTicket":      (2, 0),
            "Address":            (2, 1),
            "BodyProfile":        (2, 2),
            "Wishlist":           (2, 3),
            "Notification":       (3, 0),
            "LoyaltyAccount":     (3, 1),
            "LoyaltyTransaction": (3, 2),
            "ProductVariant":     (3, 3),
        },
        "design_grid": {
            "SessionToken":       (0, 0),
            "Account":            (0, 1),
            "AuditEvent":         (0, 2),
            "StaffRole":          (0, 3),
            "Administrator":      (1, 0),
            "StaffMember":        (1, 1),
            "Customer":           (1, 2),
            "LoyaltyTier":        (1, 3),
            "SupportTicket":      (2, 0),
            "Address":            (2, 1),
            "BodyProfile":        (2, 2),
            "Wishlist":           (2, 3),
            "Notification":       (3, 0),
            "LoyaltyAccount":     (3, 1),
            "LoyaltyTransaction": (3, 2),
            "ProductVariant":     (3, 3),
            "Money":              (3, 4),
        },
        "erd_grid": {
            "SessionToken":       (0, 0),
            "Account":            (0, 1),
            "AuditEvent":         (0, 2),
            "Administrator":      (1, 0),
            "StaffMember":        (1, 1),
            "Customer":           (1, 2),
            "SupportTicket":      (2, 0),
            "Address":            (2, 1),
            "BodyProfile":        (2, 2),
            "Wishlist":           (2, 3),
            "Notification":       (3, 0),
            "LoyaltyAccount":     (3, 1),
            "LoyaltyTransaction": (3, 2),
            "WishlistItem":       (3, 3),
            "ProductVariant":     (3, 4),
        },
        "layer_cols": [0, 8, 10],  # Auth, Engagement, Admin/Outbox
        "layer_extra_ports": [3],  # IUnitOfWork
        "layer_dtos": ["Principal", "SalesReportDTO"],
        "layer_domain_rows": [
            [("dom_Account", "Account", True, "ORM Persistable"), ("dom_Address", "Address", False, "ORM Persistable"),
             ("dom_BodyProfile", "BodyProfile", False, "ORM Persistable"), ("dom_LoyaltyAccount", "LoyaltyAccount", False, "ORM Persistable")],
            [("dom_Customer", "Customer", False, "ORM Persistable"), ("dom_StaffMember", "StaffMember", False, "ORM Persistable"),
             ("dom_Administrator", "Administrator", False, "ORM Persistable"), ("dom_SupportTicket", "SupportTicket", False, "ORM Persistable")],
        ],
        "layer_domain_inh": [("dom_Account", ["dom_Customer", "dom_StaffMember", "dom_Administrator"], "S")],
    },
    {
        "id": "m2",
        "slug": "catalogue",
        "title": "M2 - Catalogue, Merchandising & Sizing",
        "analysis_grid": {
            "Category":          (0, 0),
            "Collection":        (0, 1),
            "SizeChart":         (0, 2),
            "Lookbook":          (0, 3),
            "ProductMedia":      (1, 0),
            "Product":           (1, 1),
            "SizeMeasurement":   (1, 2),
            "ProductVariant":    (1, 3),
            "ApparelGarment":    (2, 0),
            "FootwearItem":      (2, 1),
            "FashionAccessory":  (2, 2),
        },
        "design_grid": {
            "Category":          (0, 0),
            "Collection":        (0, 1),
            "SizeChart":         (0, 2),
            "Lookbook":          (0, 3),
            "ProductMedia":      (1, 0),
            "Product":           (1, 1),
            "SizeMeasurement":   (1, 2),
            "ProductVariant":    (1, 3),
            "ApparelGarment":    (2, 0),
            "FootwearItem":      (2, 1),
            "FashionAccessory":  (2, 2),
            "Money":             (2, 3),
        },
        "erd_grid": {
            "Category":          (0, 0),
            "Collection":        (0, 1),
            "CollectionProduct": (0, 2),
            "SizeChart":         (0, 3),
            "Lookbook":          (0, 4),
            "ProductMedia":      (1, 0),
            "Product":           (1, 1),
            "SizeMeasurement":   (1, 3),
            "LookbookItem":      (1, 4),
            "ApparelGarment":    (2, 0),
            "FootwearItem":      (2, 1),
            "FashionAccessory":  (2, 2),
            "ProductVariant":    (2, 4),
        },
        "layer_cols": [1],  # Catalogue
        "layer_extra_ports": [3],  # IUnitOfWork
        "layer_dtos": ["Principal", "SearchQueryDTO"],
        "layer_domain_rows": [
            [("dom_Category", "Category", False, "ORM Persistable"), ("dom_Collection", "Collection", False, "ORM Persistable"),
             ("dom_Product", "Product", True, "ORM Persistable"), ("dom_SizeChart", "SizeChart", False, "ORM Persistable"),
             ("dom_ProductVariant", "ProductVariant", False, "ORM Persistable")],
            [("dom_Lookbook", "Lookbook", False, "ORM Persistable"), ("dom_ApparelGarment", "ApparelGarment", False, "ORM Persistable"),
             ("dom_FootwearItem", "FootwearItem", False, "ORM Persistable"), ("dom_FashionAccessory", "FashionAccessory", False, "ORM Persistable"),
             ("dom_Money", "Money", False, "valueObject")],
        ],
        "layer_domain_inh": [("dom_Product", ["dom_ApparelGarment", "dom_FootwearItem", "dom_FashionAccessory"], "S")],
    },
    {
        "id": "m3",
        "slug": "inventory",
        "title": "M3 - Inventory, Multi-Warehouse & Procurement",
        "analysis_grid": {
            "Supplier":          (0, 0),
            "PurchaseOrder":     (0, 1),
            "PurchaseOrderLine": (0, 2),
            "StaffMember":       (0, 3),
            "Warehouse":         (1, 0),
            "InventoryBalance":  (1, 1),
            "ProductVariant":    (1, 2),
            "StockMovement":     (1, 3),
            "Order":             (2, 1),
            "StockReservation":  (2, 2),
            "StaffRole":         (2, 3),
        },
        "design_grid": {
            "Supplier":          (0, 0),
            "PurchaseOrder":     (0, 1),
            "PurchaseOrderLine": (0, 2),
            "StaffMember":       (0, 3),
            "Warehouse":         (1, 0),
            "InventoryBalance":  (1, 1),
            "ProductVariant":    (1, 2),
            "StockMovement":     (1, 3),
            "Money":             (2, 0),
            "Order":             (2, 1),
            "StockReservation":  (2, 2),
            "StaffRole":         (2, 3),
        },
        "erd_grid": {
            "Supplier":          (0, 0),
            "PurchaseOrder":     (0, 1),
            "PurchaseOrderLine": (0, 2),
            "StaffMember":       (0, 3),
            "Warehouse":         (1, 0),
            "InventoryBalance":  (1, 1),
            "ProductVariant":    (1, 2),
            "StockMovement":     (1, 3),
            "Orders":            (2, 1),
            "StockReservation":  (2, 2),
        },
        "layer_cols": [5],  # Warehouse / Inventory
        "layer_extra_ports": [3],  # IUnitOfWork
        "layer_dtos": ["Principal"],
        "layer_domain_rows": [
            [("dom_Warehouse", "Warehouse", False, "ORM Persistable"), ("dom_ProductVariant", "ProductVariant", False, "ORM Persistable"),
             ("dom_InventoryBalance", "InventoryBalance", False, "ORM Persistable"), ("dom_StockReservation", "StockReservation", False, "ORM Persistable")],
            [("dom_StaffMember", "StaffMember", False, "ORM Persistable"), ("dom_Order", "Order", False, "ORM Persistable"),
             ("dom_Money", "Money", False, "valueObject"), ("dom_OutboxInbox", "StockMovement / PO", False, "ORM Persistable")],
        ],
        "layer_domain_inh": [],
    },
    {
        "id": "m4",
        "slug": "commerce",
        "title": "M4 - Cart, Checkout, Payment & Fulfilment",
        "analysis_grid": {
            "Customer":            (0, 0),
            "Cart":                (0, 1),
            "CartLine":            (0, 2),
            "ProductVariant":      (0, 3),
            "OrderStatus":         (0, 4),
            "Voucher":             (1, 0),
            "VoucherRedemption":   (1, 1),
            "Order":               (1, 2),
            "OrderLine":           (1, 3),
            "PaymentStatus":       (1, 4),
            "Payment":             (2, 1),
            "AddressSnapshot":     (2, 2),
            "Shipment":            (2, 3),
            "ShipmentStatus":      (2, 4),
            "CardPayment":         (3, 0),
            "EWalletPayment":      (3, 1),
            "BankTransferPayment": (3, 2),
            "CashOnDelivery":      (3, 3),
            "Carrier":             (3, 4),
            "StockReservation":    (4, 2),
            "TrackingEvent":       (4, 3),
        },
        "design_grid": {
            "Customer":            (0, 0),
            "Cart":                (0, 1),
            "CartLine":            (0, 2),
            "ProductVariant":      (0, 3),
            "Money":               (0, 4),
            "OrderStatus":         (0, 5),
            "Voucher":             (1, 0),
            "VoucherRedemption":   (1, 1),
            "Order":               (1, 2),
            "OrderLine":           (1, 3),
            "StockReservation":    (1, 4),
            "PaymentStatus":       (1, 5),
            "OutboxCommand":       (2, 0),
            "Payment":             (2, 1),
            "AddressSnapshot":     (2, 2),
            "Shipment":            (2, 3),
            "Carrier":             (2, 4),
            "ShipmentStatus":      (2, 5),
            "CardPayment":         (3, 0),
            "EWalletPayment":      (3, 1),
            "BankTransferPayment": (3, 2),
            "CashOnDelivery":      (3, 3),
            "TrackingEvent":       (3, 4),
            "InboxEvent":          (4, 0),
            "IPaymentGateway":     (4, 2),
            "ICarrierGateway":     (4, 4),
            "StripePaymentAdapter":(5, 1),
            "VnPayGatewayAdapter": (5, 3),
            "GhnCarrierAdapter":   (5, 4),
        },
        "erd_grid": {
            "Customer":            (0, 0),
            "Cart":                (0, 1),
            "CartLine":            (0, 2),
            "ProductVariant":      (0, 3),
            "StockReservation":    (0, 4),
            "Voucher":             (1, 0),
            "VoucherRedemption":   (1, 1),
            "Orders":              (1, 2),
            "OrderLine":           (1, 3),
            "AddressSnapshot":     (1, 4),
            "OutboxCommand":       (2, 0),
            "Payment":             (2, 1),
            "Shipment":            (2, 3),
            "Carrier":             (2, 4),
            "CardPayment":         (3, 0),
            "EWalletPayment":      (3, 1),
            "BankTransferPayment": (3, 2),
            "CashOnDelivery":      (3, 3),
            "TrackingEvent":       (3, 4),
            "InboxEvent":          (4, 0),
        },
        "layer_cols": [2, 3, 4, 6],  # Cart, Checkout, Payment, Fulfilment
        "layer_extra_ports": [5],    # IInventoryRepository (used by Checkout & Fulfilment)
        "layer_dtos": ["Principal", "CheckoutQuoteDTO", "PlaceOrderCommand", "PaymentWebhookDTO"],
        "layer_domain_rows": [
            [("dom_Cart", "Cart", False, "ORM Persistable"), ("dom_Voucher", "Voucher", False, "ORM Persistable"),
             ("dom_Order", "Order", False, "ORM Persistable"), ("dom_OrderLine", "OrderLine", False, "ORM Persistable"),
             ("dom_Payment", "Payment", True, "ORM Persistable"), ("dom_Shipment", "Shipment", False, "ORM Persistable")],
            [("dom_Money", "Money", False, "valueObject"), ("dom_StockReservation", "StockReservation", False, "ORM Persistable"),
             ("dom_CardPayment", "CardPayment", False, "ORM Persistable"), ("dom_EWalletPayment", "EWalletPayment", False, "ORM Persistable"),
             ("dom_BankTransferPayment", "BankTransferPayment", False, "ORM Persistable"), ("dom_CashOnDelivery", "CashOnDelivery", False, "ORM Persistable")],
        ],
        "layer_domain_inh": [("dom_Payment", ["dom_CardPayment", "dom_EWalletPayment", "dom_BankTransferPayment", "dom_CashOnDelivery"], "S")],
    },
    {
        "id": "m5",
        "slug": "aftersales-ai",
        "title": "M5 - After-Sales, Reverse Logistics & AI Advisory",
        "analysis_grid": {
            "Customer":          (0, 0),
            "Order":             (0, 1),
            "OrderLine":         (0, 2),
            "ProductVariant":    (0, 3),
            "ReturnStatus":      (0, 4),
            "Payment":           (1, 0),
            "ReturnRequest":     (1, 1),
            "ReturnLine":        (1, 2),
            "Inspection":        (1, 3),
            "Review":            (1, 4),
            "ReturnRemedy":      (2, 1),
            "RefundAllocation":  (2, 3),
            "Product":           (2, 4),
            "RefundRemedy":      (3, 0),
            "ExchangeRemedy":    (3, 1),
            "StoreCreditRemedy": (3, 2),
            "PolicyDocument":    (3, 3),
            "AdviceSession":     (3, 4),
            "SearchIndex":       (4, 3),
            "AIFeedback":        (4, 4),
        },
        "design_grid": {
            "Customer":          (0, 0),
            "Order":             (0, 1),
            "OrderLine":         (0, 2),
            "ProductVariant":    (0, 3),
            "Product":           (0, 4),
            "ReturnStatus":      (0, 5),
            "Payment":           (1, 0),
            "ReturnRequest":     (1, 1),
            "ReturnLine":        (1, 2),
            "Inspection":        (1, 3),
            "ProductEmbedding":  (1, 4),
            "Review":            (1, 5),
            "ReturnRemedy":      (2, 1),
            "RefundAllocation":  (2, 3),
            "SearchIndex":       (2, 4),
            "EvaluationRun":     (2, 5),
            "RefundRemedy":      (3, 0),
            "ExchangeRemedy":    (3, 1),
            "StoreCreditRemedy": (3, 2),
            "PolicyDocument":    (3, 3),
            "AdviceSession":     (3, 4),
            "AIFeedback":        (3, 5),
            "Money":             (4, 0),
            "IMultimodalEncoder":(4, 4),
            "ClipWhisperAdapter":(5, 4),
        },
        "erd_grid": {
            "Customer":          (0, 0),
            "Orders":            (0, 1),
            "OrderLine":         (0, 2),
            "ProductVariant":    (0, 3),
            "Product":           (0, 4),
            "Payment":           (1, 0),
            "ReturnRequest":     (1, 1),
            "ReturnLine":        (1, 2),
            "Inspection":        (1, 3),
            "ProductEmbedding":  (1, 4),
            "Review":            (2, 0),
            "ReturnRemedy":      (2, 1),
            "RefundAllocation":  (2, 3),
            "SearchIndex":       (2, 4),
            "RefundRemedy":      (3, 0),
            "ExchangeRemedy":    (3, 1),
            "StoreCreditRemedy": (3, 2),
            "EvaluationRun":     (3, 4),
            "PolicyDocument":    (4, 0),
            "PolicyCitation":    (4, 1),
            "AdviceSession":     (4, 2),
            "AIFeedback":        (4, 4),
        },
        "layer_cols": [7, 9],       # AfterSales, AIAdvisor
        "layer_extra_ports": [1, 3, 4],  # ICatalogueRepository, IUnitOfWork, IPaymentGateway
        "layer_dtos": ["Principal", "ReturnInspectionDTO", "SearchQueryDTO", "AdviceResponseDTO"],
        "layer_domain_rows": [
            [("dom_Order", "Order", False, "ORM Persistable"), ("dom_OrderLine", "OrderLine", False, "ORM Persistable"),
             ("dom_ReturnRequest", "ReturnRequest", False, "ORM Persistable"), ("dom_ReturnRemedy", "ReturnRemedy", True, "ORM Persistable"),
             ("dom_Inspection", "Inspection", False, "ORM Persistable"), ("dom_Review", "Review", False, "ORM Persistable")],
            [("dom_Product", "Product", False, "ORM Persistable"), ("dom_ProductVariant", "ProductVariant", False, "ORM Persistable"),
             ("dom_RefundRemedy", "RefundRemedy", False, "ORM Persistable"), ("dom_ExchangeRemedy", "ExchangeRemedy", False, "ORM Persistable"),
             ("dom_StoreCreditRemedy", "StoreCreditRemedy", False, "ORM Persistable"), ("dom_Money", "Money", False, "valueObject")],
        ],
        "layer_domain_inh": [("dom_ReturnRemedy", ["dom_RefundRemedy", "dom_ExchangeRemedy", "dom_StoreCreditRemedy"], "S")],
    },
]


def compute_subgrid_boxes(
    grid: Dict[str, Tuple[int, int]],
    measured: Dict[str, Tuple[int, int]],
    col_gap: int = 165,
    row_gap: int = 125,
    extra_w: int = 24,
) -> Tuple[Dict[str, vp.Box], List[int], List[int]]:
    max_r = max(r for r, _ in grid.values()) + 1
    max_c = max(c for _, c in grid.values()) + 1
    col_w = [185] * max_c
    row_h = [88] * max_r
    padded: Dict[str, Tuple[int, int]] = {}
    for k, (r, c) in grid.items():
        mw, mh = measured.get(k, (220, 130))
        w = max(180, mw + extra_w)
        h = max(84, mh + 18)
        padded[k] = (w, h)
        col_w[c] = max(col_w[c], w)
        row_h[r] = max(row_h[r], h)

    margin_x, margin_y = 120, 95
    col_x = [margin_x]
    for c in range(max_c - 1):
        col_x.append(col_x[-1] + col_w[c] + col_gap)
    row_y = [margin_y]
    for r in range(max_r - 1):
        row_y.append(row_y[-1] + row_h[r] + row_gap)

    boxes: Dict[str, vp.Box] = {}
    for k, (r, c) in grid.items():
        w, h = padded[k]
        boxes[k] = vp.Box(k, col_x[c] + (col_w[c] - w) // 2, row_y[r] + (row_h[r] - h) // 2, w, h)

    x_ch = [margin_x // 2] + [col_x[c] + col_w[c] + col_gap // 2 for c in range(max_c - 1)] + [col_x[-1] + col_w[-1] + margin_x // 2]
    y_ch = [margin_y // 2] + [row_y[r] + row_h[r] + row_gap // 2 for r in range(max_r - 1)] + [row_y[-1] + row_h[-1] + margin_y // 2]
    return boxes, x_ch, y_ch


def build_module_class(mod: dict, mode: str) -> None:
    """mode in ('analysis', 'design')"""
    is_design = (mode == "design")
    grid: Dict[str, Tuple[int, int]] = mod["design_grid"] if is_design else mod["analysis_grid"]
    nodes: Set[str] = set(grid.keys())
    num = "02" if is_design else "01"
    label_mode = "Design" if is_design else "Analysis"
    export_base = f"{mod['id']}-{num}-{mode}-{mod['slug']}"
    diagram_title = f"V6 | {mod['id'].upper()} {label_mode} - {mod['title'].split(' - ', 1)[1]}"
    model_pkg = f"V6_{mod['id'].upper()}_{label_mode}_{mod['slug'].replace('-', '_')}"

    print(f"  Building {diagram_title} ({len(nodes)} classifiers)...", flush=True)
    dom_map = {c["key"]: c for c in spec.DOMAIN_CLASSES}
    ext_map = {c["key"]: c for c in spec.DESIGN_EXTRA_CLASSES}

    # Filter inheritance, realizations, relationships, association classes belonging strictly inside this module!
    inh_trees = [(p, [c for c in ch if c in nodes], s) for p, ch, s in b1.INHERITANCE_TREES if p in nodes and any(c in nodes for c in ch)]
    real_trees = [(p, [c for c in ch if c in nodes], s) for p, ch, s in b2.REALIZATION_TREES if is_design and p in nodes and any(c in nodes for c in ch)]
    rels = [r for r in b1.RELATIONSHIPS if r[2] in nodes and r[3] in nodes]
    extra_rels = [r for r in b2.DESIGN_EXTRA_RELS if is_design and r[2] in nodes and r[3] in nodes]
    rel_keys_present = {r[0] for r in rels}
    assoc_classes = [ac for ac in b1.ASSOC_CLASSES if ac[1] in rel_keys_present and ac[2] in nodes]

    def make_rows(boxes, routed, ac_pts, measure_only):
        rows: List[List[object]] = [
            ["BUILD_CLASS", export_base, diagram_title, model_pkg, "" if measure_only else str(vp.V6_VPP), "1" if measure_only else "0", "1" if is_design else "0"]
        ]
        for k in grid:
            b = boxes[k]
            if k in spec.ENUMS:
                rows.append(["CLS", k, k, b.x, b.y, b.w, b.h, "", "0", "enumeration", "", "0"])
                for lit in spec.ENUMS[k]:
                    rows.append(["ENUM", k, lit])
            elif k in dom_map:
                c = dom_map[k]
                stereos = ("ORM Persistable" if c["orm"] else "") if is_design else ""
                rows.append(["CLS", k, c["name"], b.x, b.y, b.w, b.h, "", "1" if c["abstract"] else "0", stereos, "", "0"])
                if is_design:
                    for vis, an, at in c["design_attrs"]:
                        rows.append(["ATTR", k, vis, an, at, "", "0", "0"])
                    for vis, on, ret, params, is_abs in c["design_ops"]:
                        rows.append(["OP", k, vis, on, ret, params, "1" if is_abs else "0", "0"])
                else:
                    for vis, an in c["analysis_attrs"]:
                        rows.append(["ATTR", k, vis, an, "", "", "0", "0"])
                    for vis, on in c["analysis_ops"]:
                        rows.append(["OP", k, vis, on, "", "", "0", "0"])
            elif k in ext_map:
                c = ext_map[k]
                rows.append(["CLS", k, c["name"], b.x, b.y, b.w, b.h, "", "1" if c["abstract"] else "0", ",".join(c["stereos"]), "", "0"])
                for vis, an, at in c["attrs"]:
                    rows.append(["ATTR", k, vis, an, at, "", "0", "0"])
                for vis, on, ret, params, is_abs in c["ops"]:
                    rows.append(["OP", k, vis, on, ret, params, "1" if is_abs else "0", "0"])
        if not measure_only:
            for p, ch, _ in inh_trees:
                for ck in ch:
                    rk = f"gen_{p}_{ck}"
                    rows.append(["REL", rk, "Generalization", p, ck, "", "", "", "", "", "", "", vp.format_points(routed[rk])])
            for p, ch, _ in real_trees:
                for ck in ch:
                    rk = f"real_{p}_{ck}"
                    rows.append(["REL", rk, "Realization", p, ck, "", "", "", "", "", "", "", vp.format_points(routed[rk])])
            for r in rels:
                rk, kind, fk, tk, label, fr, tr, fm, tm, nav = r
                if is_design:
                    sfr = "" if fk in ("Customer", "Order", "ProductVariant") and rk != "r_cat_self" else fr
                    str_ = tr
                else:
                    sfr = fr if rk == "r_cat_self" else ""
                    str_ = tr if rk == "r_cat_self" else ""
                rows.append(["REL", rk, kind, fk, tk, label, sfr, str_, fm, tm, nav, "", vp.format_points(routed[rk])])
            for r in extra_rels:
                rk, kind, fk, tk, label, fr, tr, fm, tm, nav, stereo = r
                rows.append(["REL", rk, kind, fk, tk, label, fr, tr, fm, tm, nav, stereo, vp.format_points(routed[rk])])
            for ack, base_rk, ck in assoc_classes:
                rows.append(["REL", ack, "AssociationClass", base_rk, ck, "", "", "", "", "", "", "", vp.format_points(ac_pts[ack])])
        return rows

    # Pass 1: Measure
    dummy = {k: vp.Box(k, 50 + (i % 6) * 280, 50 + (i // 6) * 220, 240, 140) for i, k in enumerate(grid)}
    vp.send_vp_job(make_rows(dummy, {}, {}, True))
    measured = vp.read_measured(export_base)

    boxes, x_ch, y_ch = compute_subgrid_boxes(grid, measured, col_gap=170, row_gap=130, extra_w=26)
    router = vp.OrthogonalRouter(boxes, x_ch, y_ch, box_pad=12, stub_len=24)
    routed: Dict[str, List[Tuple[int, int]]] = {}
    audit_map: Dict[str, Tuple[str, str, List[Tuple[int, int]]]] = {}

    for p, ch, side in inh_trees:
        bus = router.route_tree_bus(p, ch, parent_side=side)
        for ck, pts in bus.items():
            routed[f"gen_{p}_{ck}"] = pts
            audit_map[f"gen_{p}_{ck}"] = (p, ck, pts)

    for p, ch, side in real_trees:
        bus = router.route_tree_bus(p, ch, parent_side=side)
        for ck, pts in bus.items():
            routed[f"real_{p}_{ck}"] = pts
            audit_map[f"real_{p}_{ck}"] = (p, ck, pts)

    edge_dicts = []
    for r in rels:
        e = {"key": r[0], "from": r[2], "to": r[3]}
        if r[0] == "r_var_wh":
            e["from_side"], e["to_side"] = "N", "N"
        elif r[0] == "r_cust_vouch":
            e["from_side"], e["to_side"] = "S", "N"
        edge_dicts.append(e)
    for r in extra_rels:
        edge_dicts.append({"key": r[0], "from": r[2], "to": r[3]})

    vp.assign_spread_ratios(edge_dicts, boxes)
    edge_dicts.sort(key=lambda e: abs(boxes[e["from"]].cx - boxes[e["to"]].cx) + abs(boxes[e["from"]].cy - boxes[e["to"]].cy))
    for e in edge_dicts:
        rk, fk, tk = e["key"], e["from"], e["to"]
        pts = router.route_self_loop(fk) if fk == tk else router.route_edge(fk, tk, e["from_side"], e["to_side"], e["from_ratio"], e["to_ratio"])
        routed[rk] = pts
        audit_map[rk] = (fk, tk, pts)

    ac_pts: Dict[str, List[Tuple[int, int]]] = {}
    for ack, base_rk, ck in assoc_classes:
        base_pts = routed[base_rk]
        cb = boxes[ck]
        mx, my = min([((a[0] + b[0]) // 2, (a[1] + b[1]) // 2) for a, b in zip(base_pts, base_pts[1:])],
                     key=lambda m: abs(m[0] - cb.cx) + abs(m[1] - cb.cy))
        if my <= cb.top:
            stem = vp.simplify_orthogonal([(mx, my), (cb.cx, my), (cb.cx, cb.top)])
        elif my >= cb.bottom:
            stem = vp.simplify_orthogonal([(mx, my), (cb.cx, my), (cb.cx, cb.bottom)])
        else:
            tx = cb.left if mx < cb.cx else cb.right
            stem = vp.simplify_orthogonal([(mx, my), (tx, my), (tx, cb.cy)])
        ac_pts[ack] = stem

    stats = vp.audit_routes(boxes, audit_map)
    print(f"    audit: overlaps={len(stats['box_overlaps'])}, box_hits={len(stats['edge_box_collisions'])}, crossings={stats['orthogonal_crossings']}", flush=True)
    if stats["box_overlaps"]:
        raise RuntimeError(f"Overlaps in {export_base}: {stats['box_overlaps']}")
    vp.send_vp_job(make_rows(boxes, routed, ac_pts, False))


def build_module_erd(mod: dict) -> None:
    grid: Dict[str, Tuple[int, int]] = mod["erd_grid"]
    nodes: Set[str] = set(grid.keys())
    export_base = f"{mod['id']}-03-erd-{mod['slug']}"
    diagram_title = f"V6 | {mod['id'].upper()} Data Model (ERD) - {mod['title'].split(' - ', 1)[1]}"
    model_pkg = f"V6_{mod['id'].upper()}_ERD_{mod['slug'].replace('-', '_')}"

    print(f"  Building {diagram_title} ({len(nodes)} orange tables)...", flush=True)
    sub_trees = [(p, [c for c in ch if c in nodes], pc, cc, s) for p, ch, pc, cc, s in b3.SUBTYPE_TREES if p in nodes and any(c in nodes for c in ch)]
    fks = [fk for fk in b3.FOREIGN_KEYS if fk[1] in nodes and fk[2] in nodes]

    def make_rows(boxes, routed, measure_only):
        rows: List[List[object]] = [
            ["BUILD_ERD", export_base, diagram_title, model_pkg, "" if measure_only else str(vp.V6_VPP), "1" if measure_only else "0"]
        ]
        for k in grid:
            tname, cols = b3.TABLES[k]
            b = boxes[k]
            rows.append(["TBL", k, tname, b.x, b.y, b.w, b.h, ""])
            for cn, ct, cl, cs, pk, nul, uq in cols:
                rows.append(["COL", k, cn, ct, cl, cs, pk, nul, uq, ""])
        if not measure_only:
            for p, ch, pc, cc, _ in sub_trees:
                for ck in ch:
                    rows.append(["FK", f"sub_{p}_{ck}", p, ck, pc, cc, "1", "1", "1", "0..1", "", "", "", vp.format_points(routed[f"sub_{p}_{ck}"])])
            for fk in fks:
                fk_k, pt, ct, pc, cc, ident, fm, tm, name = fk
                rows.append(["FK", fk_k, pt, ct, pc, cc, str(ident), "0", fm, tm, "", "", name, vp.format_points(routed[fk_k])])
        return rows

    dummy = {k: vp.Box(k, 50 + (i % 5) * 300, 50 + (i // 5) * 230, 250, 150) for i, k in enumerate(grid)}
    vp.send_vp_job(make_rows(dummy, {}, True))
    measured = vp.read_measured(export_base)

    boxes, x_ch, y_ch = compute_subgrid_boxes(grid, measured, col_gap=165, row_gap=125, extra_w=44)
    router = vp.OrthogonalRouter(boxes, x_ch, y_ch, box_pad=12, stub_len=24)
    routed: Dict[str, List[Tuple[int, int]]] = {}
    audit_map: Dict[str, Tuple[str, str, List[Tuple[int, int]]]] = {}

    for p, ch, _, _, side in sub_trees:
        bus = router.route_tree_bus(p, ch, parent_side=side)
        for ck, pts in bus.items():
            routed[f"sub_{p}_{ck}"] = pts
            audit_map[f"sub_{p}_{ck}"] = (p, ck, pts)

    edge_dicts = [{"key": fk[0], "from": fk[1], "to": fk[2]} for fk in fks]
    vp.assign_spread_ratios(edge_dicts, boxes)
    edge_dicts.sort(key=lambda e: abs(boxes[e["from"]].cx - boxes[e["to"]].cx) + abs(boxes[e["from"]].cy - boxes[e["to"]].cy))
    for e in edge_dicts:
        rk, fk, tk = e["key"], e["from"], e["to"]
        pts = router.route_self_loop(fk) if fk == tk else router.route_edge(fk, tk, e["from_side"], e["to_side"], e["from_ratio"], e["to_ratio"])
        routed[rk] = pts
        audit_map[rk] = (fk, tk, pts)

    stats = vp.audit_routes(boxes, audit_map)
    print(f"    audit: overlaps={len(stats['box_overlaps'])}, box_hits={len(stats['edge_box_collisions'])}, crossings={stats['orthogonal_crossings']}", flush=True)
    if stats["box_overlaps"]:
        raise RuntimeError(f"Overlaps in {export_base}: {stats['box_overlaps']}")
    vp.send_vp_job(make_rows(boxes, routed, False))


def build_module_layers(mod: dict) -> None:
    export_base = f"{mod['id']}-04-layers-{mod['slug']}"
    diagram_title = f"V6 | {mod['id'].upper()} Layered Architecture - {mod['title'].split(' - ', 1)[1]}"
    model_pkg = f"V6_{mod['id'].upper()}_Layers_{mod['slug'].replace('-', '_')}"

    main_cols: List[int] = mod["layer_cols"]
    all_port_cols: List[int] = sorted(set(main_cols) | set(mod["layer_extra_ports"]))
    col_map = {orig_c: new_i for new_i, orig_c in enumerate(all_port_cols)}
    n_cols = len(all_port_cols)

    l1 = [b4.L1_CONTROLLERS[c] for c in main_cols]
    l2 = [b4.L2_SERVICES[c] for c in main_cols]
    l3 = [b4.L3_PORTS[c] for c in all_port_cols]
    l4 = [b4.L4_ADAPTERS[c] for c in all_port_cols]
    dto_map = {d[0]: d for d in b4.L5_DTOS}
    dtos = [dto_map[k] for k in mod["layer_dtos"]]
    dom_rows = mod["layer_domain_rows"]
    dom_inh = mod["layer_domain_inh"]

    print(f"  Building {diagram_title} ({len(l1)} ctrl, {len(l2)} svc, {len(l3)} ports, {len(l4)} adapters)...", flush=True)

    # Pass 1: Measure
    mrows: List[List[object]] = [["BUILD_CLASS", export_base, diagram_title, model_pkg, "", "1", "1"]]
    for idx, (k, name, pkg, col, is_abs, stereos, attrs, ops) in enumerate(l1 + l2 + l3 + l4):
        mrows.append(["CLS", k, name, 40 + (idx % 6) * 300, 40 + (idx // 6) * 200, 260, 120, "", "1" if is_abs else "0", ",".join(stereos), "", "0"])
        for vis, on, ret, params in ops:
            mrows.append(["OP", k, vis, on, ret, params, "1" if is_abs else "0", "0"])
    for idx, (k, name, attrs) in enumerate(dtos):
        mrows.append(["CLS", k, name, 40 + idx * 240, 1000, 210, 100, "", "0", "DTO", "", "0"])
        for vis, an, at in attrs:
            mrows.append(["ATTR", k, vis, an, at, "", "0", "0"])
    vp.send_vp_job(mrows)
    measured = vp.read_measured(export_base)

    # Compute column widths aligned across L1..L4
    col_gap = 54
    pkg_pad_x = 40
    pkg_header_h = 54
    pkg_pad_bot = 32
    layer_gaps = [95, 130, 95, 95]

    col_w = [230] * n_cols
    layer_lists = [l1, l2, l3, l4]
    layer_h = [100, 100, 100, 100]
    padded: Dict[str, Tuple[int, int]] = {}
    for li, llist in enumerate(layer_lists):
        for item in llist:
            k, orig_c = item[0], item[3]
            nc = col_map[orig_c]
            mw, mh = measured.get(k, (250, 110))
            w, h = max(220, mw + 22), max(84, mh + 14)
            padded[k] = (w, h)
            col_w[nc] = max(col_w[nc], w)
            layer_h[li] = max(layer_h[li], h)

    outer_margin_x, outer_margin_y = 140, 65
    col_x = [outer_margin_x + pkg_pad_x]
    for c in range(n_cols - 1):
        col_x.append(col_x[-1] + col_w[c] + col_gap)
    full_pkg_w = max(1220, (col_x[-1] + col_w[-1] + pkg_pad_x) - outer_margin_x)

    # Re-spread columns evenly if full_pkg_w expanded for bottom L5 balance
    if n_cols > 1:
        total_w = sum(col_w)
        extra_gap = (full_pkg_w - 2 * pkg_pad_x - total_w) // (n_cols - 1)
        col_x = [outer_margin_x + pkg_pad_x]
        for c in range(n_cols - 1):
            col_x.append(col_x[-1] + col_w[c] + max(col_gap, extra_gap))

    pkg_boxes: Dict[str, vp.Box] = {}
    cls_boxes: Dict[str, vp.Box] = {}
    cur_y = outer_margin_y
    pkg_keys = ["pkg_l1", "pkg_l2", "pkg_l3", "pkg_l4"]
    pkg_titles = {
        "pkg_l1": "L1 | presentation.controller",
        "pkg_l2": "L2 | application.service",
        "pkg_l3": "L3 | application.port",
        "pkg_l4": "L4 | infrastructure.adapter",
        "pkg_dto": "L5a | application.dto",
        "pkg_domain": "L5b | domain (Zero Outgoing Dependencies)",
    }

    for li, (pk, llist) in enumerate(zip(pkg_keys, layer_lists)):
        ph = pkg_header_h + layer_h[li] + pkg_pad_bot
        pkg_boxes[pk] = vp.Box(pk, outer_margin_x, cur_y, full_pkg_w, ph)
        for item in llist:
            k, orig_c = item[0], item[3]
            nc = col_map[orig_c]
            w, h = padded[k]
            cls_boxes[k] = vp.Box(k, col_x[nc] + (col_w[nc] - w) // 2, cur_y + pkg_header_h + (layer_h[li] - h) // 2, w, h)
        cur_y += ph + layer_gaps[li]

    # Bottom Layer L5: Left DTOs (1 or 2 cols), Right Domain (2 rows)
    dto_y0 = cur_y
    dto_cols = 2 if len(dtos) >= 3 else 1
    dto_rows_cnt = (len(dtos) + dto_cols - 1) // dto_cols
    dto_col_w = [210] * dto_cols
    dto_row_h = [86] * dto_rows_cnt
    for idx, (k, _, _) in enumerate(dtos):
        r, c = idx // dto_cols, idx % dto_cols
        mw, mh = measured.get(k, (220, 96))
        w, h = max(200, mw + 22), max(84, mh + 14)
        padded[k] = (w, h)
        dto_col_w[c] = max(dto_col_w[c], w)
        dto_row_h[r] = max(dto_row_h[r], h)

    dto_gap_x, dto_gap_y = 26, 26
    dto_pkg_w = pkg_pad_x * 2 + sum(dto_col_w) + max(0, dto_cols - 1) * dto_gap_x
    dto_pkg_h = pkg_header_h + sum(dto_row_h) + max(0, dto_rows_cnt - 1) * dto_gap_y + pkg_pad_bot

    dom_gap_pkg = 46
    dom_x0 = outer_margin_x + dto_pkg_w + dom_gap_pkg
    dom_pkg_w = max(720, (outer_margin_x + full_pkg_w) - dom_x0)
    # If L5 exceeds full_pkg_w, widen L1..L4 cleanly to match right border!
    right_edge = dom_x0 + dom_pkg_w
    if right_edge > outer_margin_x + full_pkg_w:
        full_pkg_w = right_edge - outer_margin_x
        for pk in pkg_keys:
            b = pkg_boxes[pk]
            pkg_boxes[pk] = vp.Box(pk, b.x, b.y, full_pkg_w, b.h)

    n_dom_cols = max(len(r) for r in dom_rows)
    dom_cell_gap_x = 22
    dom_cell_w = (dom_pkg_w - 2 * pkg_pad_x - (n_dom_cols - 1) * dom_cell_gap_x) // n_dom_cols
    dom_cell_h = 56
    dom_row_gap = 66 if dom_inh else 36
    dom_pkg_h = max(dto_pkg_h, pkg_header_h + len(dom_rows) * dom_cell_h + (len(dom_rows) - 1) * dom_row_gap + pkg_pad_bot + 16)
    pkg_boxes["pkg_dto"] = vp.Box("pkg_dto", outer_margin_x, dto_y0, dto_pkg_w, dom_pkg_h)
    pkg_boxes["pkg_domain"] = vp.Box("pkg_domain", dom_x0, dto_y0, dom_pkg_w, dom_pkg_h)

    dto_content_h = sum(dto_row_h) + max(0, dto_rows_cnt - 1) * dto_gap_y
    dy = dto_y0 + pkg_header_h + max(0, (dom_pkg_h - pkg_header_h - pkg_pad_bot - dto_content_h) // 2)
    for r in range(dto_rows_cnt):
        dx = outer_margin_x + pkg_pad_x
        for c in range(dto_cols):
            idx = r * dto_cols + c
            if idx >= len(dtos):
                break
            k = dtos[idx][0]
            w, h = padded[k]
            cls_boxes[k] = vp.Box(k, dx + (dto_col_w[c] - w) // 2, dy + (dto_row_h[r] - h) // 2, w, h)
            dx += dto_col_w[c] + dto_gap_x
        dy += dto_row_h[r] + dto_gap_y

    dom_content_h = len(dom_rows) * dom_cell_h + (len(dom_rows) - 1) * dom_row_gap
    y_cur = dto_y0 + pkg_header_h + max(0, (dom_pkg_h - pkg_header_h - pkg_pad_bot - dom_content_h) // 2)
    for row_items in dom_rows:
        x_cur = dom_x0 + pkg_pad_x
        for k, name, is_abs, stereo in row_items:
            cls_boxes[k] = vp.Box(k, x_cur, y_cur, dom_cell_w, dom_cell_h)
            x_cur += dom_cell_w + dom_cell_gap_x
        y_cur += dom_cell_h + dom_row_gap

    # Connectors
    rel_rows: List[List[object]] = []
    l2_keys = {x[0] for x in l2}
    l3_keys = {x[0] for x in l3}

    # L1 -> L2 straight vertical
    for idx, (c_item, s_item) in enumerate(zip(l1, l2)):
        fb, tb = cls_boxes[c_item[0]], cls_boxes[s_item[0]]
        rel_rows.append(["REL", f"l12_{idx}", "Dependency", c_item[0], s_item[0], "", "", "", "", "", "", "call",
                         vp.format_points([(fb.cx, fb.bottom), (fb.cx, tb.top)])])

    # L2 -> L3 staggered corridor
    mod_l23 = [(s, p) for s, p in b4.L2_TO_L3 if s in l2_keys and p in l3_keys]
    l2_bot, l3_top = pkg_boxes["pkg_l2"].bottom, pkg_boxes["pkg_l3"].top
    corr_top, corr_bot = l2_bot + 16, l3_top - 16
    out_b: Dict[str, List[Tuple[int, int]]] = {}
    in_b: Dict[str, List[Tuple[int, int]]] = {}
    for idx, (s, p) in enumerate(mod_l23):
        out_b.setdefault(s, []).append((cls_boxes[p].cx, idx))
        in_b.setdefault(p, []).append((cls_boxes[s].cx, idx))
    out_r, in_r = {}, {}
    for s, items in out_b.items():
        items.sort()
        for pos, (_, idx) in enumerate(items):
            out_r[idx] = 0.5 if len(items) == 1 else (0.24 + 0.52 * pos / (len(items) - 1))
    for p, items in in_b.items():
        items.sort()
        for pos, (_, idx) in enumerate(items):
            in_r[idx] = 0.5 if len(items) == 1 else (0.24 + 0.52 * pos / (len(items) - 1))

    cross_l23 = []
    for idx, (s, p) in enumerate(mod_l23):
        fb, tb = cls_boxes[s], cls_boxes[p]
        sx = int(fb.x + fb.w * out_r[idx])
        tx = int(tb.x + tb.w * in_r[idx])
        if abs(sx - tx) <= 14:
            mx = (sx + tx) // 2
            rel_rows.append(["REL", f"l23_{idx}", "Dependency", s, p, "", "", "", "", "", "", "use",
                             vp.format_points([(mx, fb.bottom), (mx, tb.top)])])
        else:
            cross_l23.append((abs(sx - tx), idx, s, p, sx, tx))
    cross_l23.sort()
    for rank, (_, idx, s, p, sx, tx) in enumerate(cross_l23):
        fb, tb = cls_boxes[s], cls_boxes[p]
        ty = int(corr_top + (corr_bot - corr_top) * ((rank + 0.5) / max(1, len(cross_l23))))
        rel_rows.append(["REL", f"l23_{idx}", "Dependency", s, p, "", "", "", "", "", "", "use",
                         vp.format_points(vp.simplify_orthogonal([(sx, fb.bottom), (sx, ty), (tx, ty), (tx, tb.top)]))])

    # L4 --|> L3 straight vertical Realizations
    for idx, (p_item, a_item) in enumerate(zip(l3, l4)):
        pb, ab = cls_boxes[p_item[0]], cls_boxes[a_item[0]]
        rel_rows.append(["REL", f"l43_{idx}", "Realization", p_item[0], a_item[0], "", "", "", "", "", "", "",
                         vp.format_points([(pb.cx, pb.bottom), (pb.cx, ab.top)])])

    # Internal domain inheritance
    if dom_inh:
        dom_router = vp.OrthogonalRouter(cls_boxes, [], [])
        for pk, ch, side in dom_inh:
            for ck, pts in dom_router.route_tree_bus(pk, ch, parent_side=side, bus_offset=28).items():
                rel_rows.append(["REL", f"dgen_{pk}_{ck}", "Generalization", pk, ck, "", "", "", "", "", "", "", vp.format_points(pts)])

    # Outer-margin package dependencies
    p1, p2, p3, p4 = pkg_boxes["pkg_l1"], pkg_boxes["pkg_l2"], pkg_boxes["pkg_l3"], pkg_boxes["pkg_l4"]
    pdto, pdom = pkg_boxes["pkg_dto"], pkg_boxes["pkg_domain"]
    lx1, lx2 = outer_margin_x - 42, outer_margin_x - 84
    rx1, rx2 = outer_margin_x + full_pkg_w + 42, outer_margin_x + full_pkg_w + 84
    rel_rows.append(["REL", "p_l1_dto", "Dependency", "pkg_l1", "pkg_dto", "", "", "", "", "", "", "use",
                     vp.format_points([(p1.left, p1.cy), (lx2, p1.cy), (lx2, pdto.y + int(pdto.h * 0.35)), (pdto.left, pdto.y + int(pdto.h * 0.35))])])
    rel_rows.append(["REL", "p_l2_dto", "Dependency", "pkg_l2", "pkg_dto", "", "", "", "", "", "", "create",
                     vp.format_points([(p2.left, p2.cy), (lx1, p2.cy), (lx1, pdto.y + int(pdto.h * 0.65)), (pdto.left, pdto.y + int(pdto.h * 0.65))])])
    rel_rows.append(["REL", "p_l2_dom", "Dependency", "pkg_l2", "pkg_domain", "", "", "", "", "", "", "use",
                     vp.format_points([(p2.right, p2.cy), (rx2, p2.cy), (rx2, pdom.y + int(pdom.h * 0.28)), (pdom.right, pdom.y + int(pdom.h * 0.28))])])
    rel_rows.append(["REL", "p_l3_dom", "Dependency", "pkg_l3", "pkg_domain", "", "", "", "", "", "", "use",
                     vp.format_points([(p3.right, p3.cy), (rx1, p3.cy), (rx1, pdom.y + int(pdom.h * 0.52)), (pdom.right, pdom.y + int(pdom.h * 0.52))])])
    rel_rows.append(["REL", "p_l4_dom", "Dependency", "pkg_l4", "pkg_domain", "", "", "", "", "", "", "persist",
                     vp.format_points([(p4.right, p4.cy), (rx1 - 20, p4.cy), (rx1 - 20, pdom.y + int(pdom.h * 0.76)), (pdom.right, pdom.y + int(pdom.h * 0.76))])])

    rows: List[List[object]] = [["BUILD_CLASS", export_base, diagram_title, model_pkg, str(vp.V6_VPP), "0", "1"]]
    for pk in ("pkg_l1", "pkg_l2", "pkg_l3", "pkg_l4", "pkg_dto", "pkg_domain"):
        pb = pkg_boxes[pk]
        rows.append(["PKG", pk, pkg_titles[pk], pb.x, pb.y, pb.w, pb.h, "", "", "layer"])
    for llist in layer_lists:
        for k, name, pkg, col, is_abs, stereos, attrs, ops in llist:
            b = cls_boxes[k]
            rows.append(["CLS", k, name, b.x, b.y, b.w, b.h, pkg, "1" if is_abs else "0", ",".join(stereos), "", "0"])
            for vis, on, ret, params in ops:
                rows.append(["OP", k, vis, on, ret, params, "1" if is_abs else "0", "0"])
    for k, name, attrs in dtos:
        b = cls_boxes[k]
        rows.append(["CLS", k, name, b.x, b.y, b.w, b.h, "pkg_dto", "0", "DTO", "", "0"])
        for vis, an, at in attrs:
            rows.append(["ATTR", k, vis, an, at, "", "0", "0"])
    for row_items in dom_rows:
        for k, name, is_abs, stereo in row_items:
            b = cls_boxes[k]
            rows.append(["CLS", k, name, b.x, b.y, b.w, b.h, "pkg_domain", "1" if is_abs else "0", stereo, "", "1"])
    rows.extend(rel_rows)

    overlaps = vp.check_box_overlaps(cls_boxes, margin=4)
    if overlaps:
        raise RuntimeError(f"Overlaps in {export_base}: {overlaps}")
    vp.send_vp_job(rows)


def main():
    selected = set(sys.argv[1:]) if len(sys.argv) > 1 else {m["id"] for m in MODULES}
    for mod in MODULES:
        if mod["id"] not in selected:
            continue
        print(f"\n=== MODULE {mod['id'].upper()}: {mod['title']} ===", flush=True)
        build_module_class(mod, "analysis")
        build_module_class(mod, "design")
        build_module_erd(mod)
        build_module_layers(mod)
    print("\n=== ALL SELECTED MODULE DIAGRAMS BUILT ===", flush=True)


if __name__ == "__main__":
    main()
