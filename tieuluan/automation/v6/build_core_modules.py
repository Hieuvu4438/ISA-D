"""
Build Modular Subsystem Diagrams for the V6 Core Thesis Edition
(5 Core Modules x 4 Views = 20 Diagrams) inside:
  - D:/PROJECTS/ISA-D/tieuluan/v6-core/diagrams/AtelierFashion_V6_Core.vpp
  - Exports directly to D:/PROJECTS/ISA-D/tieuluan/v6-core/diagrams/core-m1-.. through core-m5-..

Uses 100% Visual Paradigm native default colors (blue UML, orange ERD)
and strictly filters to the Core Edition scope (42 tables, 6 vertical slices).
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
import build_modules as bm

CORE_VPP = vp.ROOT / "v6-core" / "diagrams" / "AtelierFashion_V6_Core.vpp"
CORE_OUT = vp.ROOT / "v6-core" / "diagrams"

# Core L2->L3 edges matching Core | 04 - Layered Architecture Diagram (6 core ports: 0,1,2,3,4,9)
CORE_L2_TO_L3 = [
    ("AuthAccountService", "IAccountRepository"),
    ("AuthAccountService", "IUnitOfWork"),
    ("CatalogueMerchandisingService", "ICatalogueRepository"),
    ("CatalogueMerchandisingService", "IUnitOfWork"),
    ("CheckoutOrderService", "ICartOrderRepository"),
    ("CheckoutOrderService", "IUnitOfWork"),
    ("PaymentReconciliationService", "IPaymentGateway"),
    ("PaymentReconciliationService", "IUnitOfWork"),
    ("ReturnRemedyService", "ICartOrderRepository"),
    ("ReturnRemedyService", "IPaymentGateway"),
    ("ReturnRemedyService", "IUnitOfWork"),
    ("AIDiscoveryAdviceService", "IMultimodalSearchEngine"),
    ("AIDiscoveryAdviceService", "ICatalogueRepository"),
]

CORE_MODULES = [
    {
        "id": "core-m1",
        "code": "M1",
        "slug": "identity",
        "title": "M1 - Identity, Access & Addresses",
        "analysis_grid": {
            "Account":       (0, 1),
            "StaffRole":     (0, 2),
            "Administrator": (1, 0),
            "StaffMember":   (1, 1),
            "Customer":      (1, 2),
            "Address":       (2, 2),
        },
        "design_grid": {
            "SessionToken":  (0, 0),
            "Account":       (0, 1),
            "StaffRole":     (0, 2),
            "Administrator": (1, 0),
            "StaffMember":   (1, 1),
            "Customer":      (1, 2),
            "Address":       (2, 2),
        },
        "erd_grid": {
            "SessionToken":  (0, 0),
            "Account":       (0, 1),
            "Administrator": (1, 0),
            "StaffMember":   (1, 1),
            "Customer":      (1, 2),
            "Address":       (2, 2),
        },
        "layer_cols": [0],          # AuthController / AuthAccountService
        "port_cols":  [0, 3],       # IAccountRepository, IUnitOfWork
        "layer_dtos": ["Principal"],
        "layer_domain_rows": [
            [("dom_Account", "Account", True, "ORM Persistable"), ("dom_SessionToken", "SessionToken", False, "ORM Persistable"),
             ("dom_Address", "Address", False, "ORM Persistable")],
            [("dom_Customer", "Customer", False, "ORM Persistable"), ("dom_StaffMember", "StaffMember", False, "ORM Persistable"),
             ("dom_Administrator", "Administrator", False, "ORM Persistable")],
        ],
        "layer_domain_inh": [("dom_Account", ["dom_Customer", "dom_StaffMember", "dom_Administrator"], "S")],
    },
    {
        "id": "core-m2",
        "code": "M2",
        "slug": "catalogue",
        "title": "M2 - Fashion Catalogue & Sizing",
        "analysis_grid": {
            "Category":         (0, 0),
            "Collection":       (0, 1),
            "SizeChart":        (0, 2),
            "Product":          (1, 1),
            "SizeMeasurement":  (1, 2),
            "ProductVariant":   (1, 3),
            "ApparelGarment":   (2, 0),
            "FootwearItem":     (2, 1),
            "FashionAccessory": (2, 2),
        },
        "design_grid": {
            "Category":         (0, 0),
            "Collection":       (0, 1),
            "SizeChart":        (0, 2),
            "Money":            (0, 3),
            "Product":          (1, 1),
            "SizeMeasurement":  (1, 2),
            "ProductVariant":   (1, 3),
            "ApparelGarment":   (2, 0),
            "FootwearItem":     (2, 1),
            "FashionAccessory": (2, 2),
        },
        "erd_grid": {
            "Category":          (0, 0),
            "Collection":        (0, 1),
            "CollectionProduct": (0, 2),
            "SizeChart":         (0, 3),
            "Product":           (1, 1),
            "SizeMeasurement":   (1, 3),
            "ApparelGarment":    (2, 0),
            "FootwearItem":      (2, 1),
            "FashionAccessory":  (2, 2),
            "ProductVariant":    (2, 3),
        },
        "layer_cols": [1],          # CatalogueController / CatalogueMerchandisingService
        "port_cols":  [1, 3],       # ICatalogueRepository, IUnitOfWork
        "layer_dtos": ["Principal", "SearchQueryDTO"],
        "layer_domain_rows": [
            [("dom_Category", "Category", False, "ORM Persistable"), ("dom_Collection", "Collection", False, "ORM Persistable"),
             ("dom_Product", "Product", True, "ORM Persistable"), ("dom_SizeChart", "SizeChart", False, "ORM Persistable")],
            [("dom_ProductVariant", "ProductVariant", False, "ORM Persistable"), ("dom_ApparelGarment", "ApparelGarment", False, "ORM Persistable"),
             ("dom_FootwearItem", "FootwearItem", False, "ORM Persistable"), ("dom_FashionAccessory", "FashionAccessory", False, "ORM Persistable")],
        ],
        "layer_domain_inh": [("dom_Product", ["dom_ApparelGarment", "dom_FootwearItem", "dom_FashionAccessory"], "S")],
    },
    {
        "id": "core-m3",
        "code": "M3",
        "slug": "inventory",
        "title": "M3 - Inventory & Atomic Stock Holds",
        "analysis_grid": {
            "ProductVariant":   (0, 0),
            "InventoryBalance": (0, 1),
            "Warehouse":        (0, 2),
            "Order":            (1, 0),
            "StockReservation": (1, 1),
            "OrderStatus":      (1, 2),
        },
        "design_grid": {
            "ProductVariant":   (0, 0),
            "InventoryBalance": (0, 1),
            "Warehouse":        (0, 2),
            "Order":            (1, 0),
            "StockReservation": (1, 1),
            "OutboxCommand":    (1, 2),
        },
        "erd_grid": {
            "ProductVariant":   (0, 0),
            "InventoryBalance": (0, 1),
            "Warehouse":        (0, 2),
            "Orders":           (1, 0),
            "StockReservation": (1, 1),
            "OutboxCommand":    (1, 2),
        },
        "layer_cols": [3],          # CheckoutController / CheckoutOrderService (owns core reservations)
        "port_cols":  [2, 3],       # ICartOrderRepository, IUnitOfWork
        "layer_dtos": ["Principal", "PlaceOrderCommand"],
        "layer_domain_rows": [
            [("dom_Warehouse", "Warehouse", False, "ORM Persistable"), ("dom_ProductVariant", "ProductVariant", False, "ORM Persistable"),
             ("dom_InventoryBalance", "InventoryBalance", False, "ORM Persistable")],
            [("dom_Order", "Order", False, "ORM Persistable"), ("dom_StockReservation", "StockReservation", False, "ORM Persistable"),
             ("dom_OutboxCommand", "OutboxCommand", False, "ORM Persistable")],
        ],
        "layer_domain_inh": [],
    },
    {
        "id": "core-m4",
        "code": "M4",
        "slug": "commerce",
        "title": "M4 - Cart, Checkout, Payment & Shipment",
        "analysis_grid": {
            "Customer":          (0, 0),
            "Cart":              (0, 1),
            "CartLine":          (0, 2),
            "ProductVariant":    (0, 3),
            "OrderStatus":       (0, 4),
            "Voucher":           (1, 0),
            "VoucherRedemption": (1, 1),
            "Order":             (1, 2),
            "OrderLine":         (1, 3),
            "PaymentStatus":     (1, 4),
            "Payment":           (2, 1),
            "AddressSnapshot":   (2, 2),
            "Shipment":          (2, 3),
            "TrackingEvent":     (2, 4),
            "CardPayment":       (3, 0),
            "EWalletPayment":    (3, 1),
            "CashOnDelivery":    (3, 2),
            "StockReservation":  (3, 3),
        },
        "design_grid": {
            "Customer":             (0, 0),
            "Cart":                 (0, 1),
            "CartLine":             (0, 2),
            "ProductVariant":       (0, 3),
            "Money":                (0, 4),
            "Voucher":              (1, 0),
            "VoucherRedemption":    (1, 1),
            "Order":                (1, 2),
            "OrderLine":            (1, 3),
            "OrderStatus":          (1, 4),
            "OutboxCommand":        (2, 0),
            "Payment":              (2, 1),
            "AddressSnapshot":      (2, 2),
            "Shipment":             (2, 3),
            "PaymentStatus":        (2, 4),
            "CardPayment":          (3, 0),
            "EWalletPayment":       (3, 1),
            "CashOnDelivery":       (3, 2),
            "TrackingEvent":        (3, 3),
            "StockReservation":     (3, 4),
            "IPaymentGateway":      (4, 1),
            "StripePaymentAdapter": (5, 0),
            "VnPayGatewayAdapter":  (5, 2),
        },
        "erd_grid": {
            "Customer":          (0, 0),
            "Cart":              (0, 1),
            "CartLine":          (0, 2),
            "ProductVariant":    (0, 3),
            "StockReservation":  (0, 4),
            "Voucher":           (1, 0),
            "VoucherRedemption": (1, 1),
            "Orders":            (1, 2),
            "OrderLine":         (1, 3),
            "AddressSnapshot":   (1, 4),
            "OutboxCommand":     (2, 0),
            "Payment":           (2, 1),
            "Shipment":          (2, 3),
            "TrackingEvent":     (2, 4),
            "CardPayment":       (3, 0),
            "EWalletPayment":    (3, 1),
            "CashOnDelivery":    (3, 2),
        },
        "layer_cols": [3, 4],       # Checkout, PaymentWebhook
        "port_cols":  [2, 3, 4],    # ICartOrderRepository, IUnitOfWork, IPaymentGateway
        "layer_dtos": ["Principal", "CheckoutQuoteDTO", "PlaceOrderCommand"],
        "layer_domain_rows": [
            [("dom_Cart", "Cart", False, "ORM Persistable"), ("dom_Voucher", "Voucher", False, "ORM Persistable"),
             ("dom_Order", "Order", False, "ORM Persistable"), ("dom_Payment", "Payment", True, "ORM Persistable"),
             ("dom_Shipment", "Shipment", False, "ORM Persistable")],
            [("dom_Money", "Money", False, "valueObject"), ("dom_OrderLine", "OrderLine", False, "ORM Persistable"),
             ("dom_CardPayment", "CardPayment", False, "ORM Persistable"), ("dom_EWalletPayment", "EWalletPayment", False, "ORM Persistable"),
             ("dom_CashOnDelivery", "CashOnDelivery", False, "ORM Persistable")],
        ],
        "layer_domain_inh": [("dom_Payment", ["dom_CardPayment", "dom_EWalletPayment", "dom_CashOnDelivery"], "S")],
    },
    {
        "id": "core-m5",
        "code": "M5",
        "slug": "aftersales-ai",
        "title": "M5 - Returns, Reviews & AI Discovery",
        "analysis_grid": {
            "Customer":       (0, 0),
            "Order":          (0, 1),
            "OrderLine":      (0, 2),
            "ProductVariant": (0, 3),
            "ReturnStatus":   (0, 4),
            "Payment":        (1, 0),
            "ReturnRequest":  (1, 1),
            "ReturnLine":     (1, 2),
            "Inspection":     (1, 3),
            "Review":         (1, 4),
            "PolicyDocument": (2, 0),
            "ReturnRemedy":   (2, 2),
            "SearchIndex":    (2, 4),
            "RefundRemedy":   (3, 1),
            "ExchangeRemedy": (3, 3),
        },
        "design_grid": {
            "Customer":           (0, 0),
            "Order":              (0, 1),
            "OrderLine":          (0, 2),
            "ProductVariant":     (0, 3),
            "ReturnStatus":       (0, 4),
            "Payment":            (1, 0),
            "ReturnRequest":      (1, 1),
            "ReturnLine":         (1, 2),
            "Inspection":         (1, 3),
            "Review":             (1, 4),
            "PolicyDocument":     (2, 0),
            "ReturnRemedy":       (2, 2),
            "SearchIndex":        (2, 4),
            "Money":              (3, 0),
            "RefundRemedy":       (3, 1),
            "ExchangeRemedy":     (3, 2),
            "IMultimodalEncoder": (3, 4),
            "ClipWhisperAdapter": (4, 4),
        },
        "erd_grid": {
            "Customer":       (0, 0),
            "Orders":         (0, 1),
            "OrderLine":      (0, 2),
            "ProductVariant": (0, 3),
            "Payment":        (1, 0),
            "ReturnRequest":  (1, 1),
            "ReturnLine":     (1, 2),
            "Inspection":     (1, 3),
            "Review":         (2, 0),
            "ReturnRemedy":   (2, 2),
            "PolicyDocument": (2, 3),
            "RefundRemedy":   (3, 1),
            "ExchangeRemedy": (3, 2),
            "SearchIndex":    (3, 3),
        },
        "layer_cols": [7, 9],             # AfterSales, AIAdvisor
        "port_cols":  [1, 2, 3, 4, 9],    # ICatalogueRepo, ICartOrderRepo, IUnitOfWork, IPaymentGateway, IMultimodalSearchEngine
        "layer_dtos": ["Principal", "SearchQueryDTO"],
        "layer_domain_rows": [
            [("dom_Order", "Order", False, "ORM Persistable"), ("dom_ReturnRequest", "ReturnRequest", False, "ORM Persistable"),
             ("dom_ReturnRemedy", "ReturnRemedy", True, "ORM Persistable"), ("dom_Inspection", "Inspection", False, "ORM Persistable"),
             ("dom_Review", "Review", False, "ORM Persistable")],
            [("dom_PolicyDocument", "PolicyDocument", False, "ORM Persistable"), ("dom_SearchIndex", "SearchIndex", False, "ORM Persistable"),
             ("dom_RefundRemedy", "RefundRemedy", False, "ORM Persistable"), ("dom_ExchangeRemedy", "ExchangeRemedy", False, "ORM Persistable"),
             ("dom_Money", "Money", False, "valueObject")],
        ],
        "layer_domain_inh": [("dom_ReturnRemedy", ["dom_RefundRemedy", "dom_ExchangeRemedy"], "S")],
    },
]


def build_core_mod_class(mod: dict, mode: str) -> None:
    is_design = (mode == "design")
    grid: Dict[str, Tuple[int, int]] = mod["design_grid"] if is_design else mod["analysis_grid"]
    nodes: Set[str] = set(grid.keys())
    num = "02" if is_design else "01"
    label_mode = "Design" if is_design else "Analysis"
    export_base = f"{mod['id']}-{num}-{mode}-{mod['slug']}"
    diagram_title = f"Core | {mod['code']} {label_mode} - {mod['title'].split(' - ', 1)[1]}"
    model_pkg = f"Core_{mod['code']}_{label_mode}_{mod['slug'].replace('-', '_')}"

    print(f"  Building {diagram_title} ({len(nodes)} classifiers)...", flush=True)
    dom_map = {c["key"]: c for c in spec.DOMAIN_CLASSES}
    ext_map = {c["key"]: c for c in spec.DESIGN_EXTRA_CLASSES}

    inh_trees = [(p, [c for c in ch if c in nodes], s) for p, ch, s in b1.INHERITANCE_TREES if p in nodes and any(c in nodes for c in ch)]
    real_trees = [(p, [c for c in ch if c in nodes], s) for p, ch, s in b2.REALIZATION_TREES if is_design and p in nodes and any(c in nodes for c in ch)]
    rels = [r for r in b1.RELATIONSHIPS if r[2] in nodes and r[3] in nodes]
    extra_rels = [r for r in b2.DESIGN_EXTRA_RELS if is_design and r[2] in nodes and r[3] in nodes]
    rel_keys_present = {r[0] for r in rels}
    assoc_classes = [ac for ac in b1.ASSOC_CLASSES if ac[1] in rel_keys_present and ac[2] in nodes]

    def make_rows(boxes, routed, ac_pts, measure_only):
        rows: List[List[object]] = [
            ["BUILD_CLASS", export_base, diagram_title, model_pkg, "" if measure_only else str(CORE_VPP), "1" if measure_only else "0", "1" if is_design else "0"]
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

    dummy = {k: vp.Box(k, 50 + (i % 5) * 280, 50 + (i // 5) * 220, 240, 140) for i, k in enumerate(grid)}
    vp.send_vp_job(make_rows(dummy, {}, {}, True))
    measured = vp.read_measured(export_base)

    boxes, x_ch, y_ch = bm.compute_subgrid_boxes(grid, measured, col_gap=170, row_gap=130, extra_w=26)
    router = vp.OrthogonalRouter(boxes, x_ch, y_ch, box_pad=12, stub_len=24)
    routed: Dict[str, List[Tuple[int, int]]] = {}
    audit_map: Dict[str, Tuple[str, str, List[Tuple[int, int]]]] = {}

    for p, ch, side in inh_trees:
        for ck, pts in router.route_tree_bus(p, ch, parent_side=side).items():
            routed[f"gen_{p}_{ck}"] = pts
            audit_map[f"gen_{p}_{ck}"] = (p, ck, pts)
    for p, ch, side in real_trees:
        for ck, pts in router.route_tree_bus(p, ch, parent_side=side).items():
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


def build_core_mod_erd(mod: dict) -> None:
    grid: Dict[str, Tuple[int, int]] = mod["erd_grid"]
    nodes: Set[str] = set(grid.keys())
    export_base = f"{mod['id']}-03-erd-{mod['slug']}"
    diagram_title = f"Core | {mod['code']} Data Model (ERD) - {mod['title'].split(' - ', 1)[1]}"
    model_pkg = f"Core_{mod['code']}_ERD_{mod['slug'].replace('-', '_')}"

    print(f"  Building {diagram_title} ({len(nodes)} orange tables)...", flush=True)
    sub_trees = [(p, [c for c in ch if c in nodes], pc, cc, s) for p, ch, pc, cc, s in b3.SUBTYPE_TREES if p in nodes and any(c in nodes for c in ch)]
    fks = [fk for fk in b3.FOREIGN_KEYS if fk[1] in nodes and fk[2] in nodes]

    def make_rows(boxes, routed, measure_only):
        rows: List[List[object]] = [
            ["BUILD_ERD", export_base, diagram_title, model_pkg, "" if measure_only else str(CORE_VPP), "1" if measure_only else "0"]
        ]
        for k in grid:
            tname, cols = b3.TABLES[k]
            b = boxes[k]
            rows.append(["TBL", k, tname, b.x, b.y, b.w, b.h, ""])
            for cn, ct, cl, cs, pk, nul, uq in cols:
                if k == "Shipment" and cn == "CarrierID":
                    continue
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

    boxes, x_ch, y_ch = bm.compute_subgrid_boxes(grid, measured, col_gap=165, row_gap=125, extra_w=44)
    router = vp.OrthogonalRouter(boxes, x_ch, y_ch, box_pad=12, stub_len=24)
    routed: Dict[str, List[Tuple[int, int]]] = {}
    audit_map: Dict[str, Tuple[str, str, List[Tuple[int, int]]]] = {}

    for p, ch, _, _, side in sub_trees:
        for ck, pts in router.route_tree_bus(p, ch, parent_side=side).items():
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


def build_core_mod_layers(mod: dict) -> None:
    export_base = f"{mod['id']}-04-layers-{mod['slug']}"
    diagram_title = f"Core | {mod['code']} Layered Architecture - {mod['title'].split(' - ', 1)[1]}"
    model_pkg = f"Core_{mod['code']}_Layers_{mod['slug'].replace('-', '_')}"

    main_cols: List[int] = mod["layer_cols"]
    port_cols: List[int] = mod["port_cols"]
    n_cols = max(len(main_cols), len(port_cols))

    l1 = [b4.L1_CONTROLLERS[c] for c in main_cols]
    l2 = [b4.L2_SERVICES[c] for c in main_cols]
    l3 = [b4.L3_PORTS[c] for c in port_cols]
    l4 = [b4.L4_ADAPTERS[c] for c in port_cols]
    dto_map = {d[0]: d for d in b4.L5_DTOS}
    dtos = [dto_map[k] for k in mod["layer_dtos"]]
    dom_rows = mod["layer_domain_rows"]
    dom_inh = mod["layer_domain_inh"]

    print(f"  Building {diagram_title} ({len(l1)} ctrl, {len(l2)} svc, {len(l3)} ports, {len(l4)} adapters)...", flush=True)

    # Pass 1: Measure
    mrows: List[List[object]] = [["BUILD_CLASS", export_base, diagram_title, model_pkg, "", "1", "1"]]
    for idx, (k, name, pkg, col, is_abs, stereos, attrs, ops) in enumerate(l1 + l2 + l3 + l4):
        mrows.append(["CLS", k, name, 40 + (idx % 5) * 300, 40 + (idx // 5) * 200, 260, 120, "", "1" if is_abs else "0", ",".join(stereos), "", "0"])
        for vis, on, ret, params in ops:
            mrows.append(["OP", k, vis, on, ret, params, "1" if is_abs else "0", "0"])
    for idx, (k, name, attrs) in enumerate(dtos):
        mrows.append(["CLS", k, name, 40 + idx * 240, 1000, 210, 100, "", "0", "DTO", "", "0"])
        for vis, an, at in attrs:
            mrows.append(["ATTR", k, vis, an, at, "", "0", "0"])
    vp.send_vp_job(mrows)
    measured = vp.read_measured(export_base)

    col_gap = 56
    pkg_pad_x, pkg_header_h, pkg_pad_bot = 42, 54, 30
    layer_gaps = [86, 130, 86, 90]

    padded: Dict[str, Tuple[int, int]] = {}
    layer_lists = [l1, l2, l3, l4]
    layer_h = [100, 100, 100, 100]
    col_w = [250] * n_cols
    for li, llist in enumerate(layer_lists):
        for ci, item in enumerate(llist):
            k = item[0]
            mw, mh = measured.get(k, (250, 110))
            w, h = max(230, mw + 24), max(84, mh + 14)
            padded[k] = (w, h)
            col_w[ci] = max(col_w[ci], w)
            layer_h[li] = max(layer_h[li], h)

    outer_margin_x, outer_margin_y = 140, 60
    # Compute minimum width required by bottom L5 (DTOs + Domain)
    dto_w_list = [max(200, measured.get(d[0], (210, 90))[0] + 22) for d in dtos]
    dto_h_list = [max(82, measured.get(d[0], (210, 90))[1] + 14) for d in dtos]
    dto_pkg_w = pkg_pad_x * 2 + max(dto_w_list)
    dom_cols_n = max(len(r) for r in dom_rows)
    dom_cell_w_min, dom_cell_gap_x = 165, 22
    min_dom_w = pkg_pad_x * 2 + dom_cols_n * dom_cell_w_min + (dom_cols_n - 1) * dom_cell_gap_x
    min_full_w = dto_pkg_w + 46 + min_dom_w

    natural_w = pkg_pad_x * 2 + sum(col_w) + max(0, n_cols - 1) * col_gap
    full_pkg_w = max(natural_w, min_full_w)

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
        "pkg_domain": "L5b | domain (Core Domain Model — Zero Outgoing Dependencies)",
    }

    for li, (pk, llist) in enumerate(zip(pkg_keys, layer_lists)):
        ph = pkg_header_h + layer_h[li] + pkg_pad_bot
        pkg_boxes[pk] = vp.Box(pk, outer_margin_x, cur_y, full_pkg_w, ph)
        row_total_w = sum(padded[it[0]][0] for it in llist) + max(0, len(llist) - 1) * col_gap
        start_x = outer_margin_x + (full_pkg_w - row_total_w) // 2
        cx_cur = start_x
        for item in llist:
            k = item[0]
            w, h = padded[k]
            cls_boxes[k] = vp.Box(k, cx_cur, cur_y + pkg_header_h + (layer_h[li] - h) // 2, w, h)
            cx_cur += w + col_gap
        cur_y += ph + layer_gaps[li]

    # Bottom L5: DTO stack on left + Domain grid on right
    dto_y0 = cur_y
    dto_gap_y = 22
    dto_content_h = sum(dto_h_list) + max(0, len(dto_h_list) - 1) * dto_gap_y
    dom_cell_h, dom_row_gap = 56, 62
    dom_content_h = len(dom_rows) * dom_cell_h + max(0, len(dom_rows) - 1) * dom_row_gap
    l5_h = pkg_header_h + max(dto_content_h, dom_content_h) + pkg_pad_bot + 16

    dom_x0 = outer_margin_x + dto_pkg_w + 46
    dom_pkg_w = (outer_margin_x + full_pkg_w) - dom_x0
    dom_cell_w = (dom_pkg_w - 2 * pkg_pad_x - max(0, dom_cols_n - 1) * dom_cell_gap_x) // dom_cols_n

    pkg_boxes["pkg_dto"] = vp.Box("pkg_dto", outer_margin_x, dto_y0, dto_pkg_w, l5_h)
    pkg_boxes["pkg_domain"] = vp.Box("pkg_domain", dom_x0, dto_y0, dom_pkg_w, l5_h)

    dy = dto_y0 + pkg_header_h + max(0, (l5_h - pkg_header_h - pkg_pad_bot - dto_content_h) // 2)
    for (k, _, _), w, h in zip(dtos, dto_w_list, dto_h_list):
        cls_boxes[k] = vp.Box(k, outer_margin_x + (dto_pkg_w - w) // 2, dy, w, h)
        dy += h + dto_gap_y

    y_cur = dto_y0 + pkg_header_h + max(0, (l5_h - pkg_header_h - pkg_pad_bot - dom_content_h) // 2)
    for row_items in dom_rows:
        row_w = len(row_items) * dom_cell_w + max(0, len(row_items) - 1) * dom_cell_gap_x
        x_cur = dom_x0 + (dom_pkg_w - row_w) // 2
        for k, name, is_abs, stereo in row_items:
            cls_boxes[k] = vp.Box(k, x_cur, y_cur, dom_cell_w, dom_cell_h)
            x_cur += dom_cell_w + dom_cell_gap_x
        y_cur += dom_cell_h + dom_row_gap

    rel_rows: List[List[object]] = []
    l2_keys = {x[0] for x in l2}
    l3_keys = {x[0] for x in l3}

    for idx, (ci, si) in enumerate(zip(l1, l2)):
        fb, tb = cls_boxes[ci[0]], cls_boxes[si[0]]
        rel_rows.append(["REL", f"l12_{idx}", "Dependency", ci[0], si[0], "", "", "", "", "", "", "call",
                         vp.format_points([(fb.cx, fb.bottom), (fb.cx, tb.top)])])

    mod_l23 = [(s, p) for s, p in CORE_L2_TO_L3 if s in l2_keys and p in l3_keys]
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
        sx, tx = int(fb.x + fb.w * out_r[idx]), int(tb.x + tb.w * in_r[idx])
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

    for idx, (pi, ai) in enumerate(zip(l3, l4)):
        pb, ab = cls_boxes[pi[0]], cls_boxes[ai[0]]
        rel_rows.append(["REL", f"l43_{idx}", "Realization", pi[0], ai[0], "", "", "", "", "", "", "",
                         vp.format_points([(pb.cx, pb.bottom), (pb.cx, ab.top)])])

    if dom_inh:
        dom_router = vp.OrthogonalRouter(cls_boxes, [], [])
        for pk, ch, side in dom_inh:
            for ck, pts in dom_router.route_tree_bus(pk, ch, parent_side=side, bus_offset=28).items():
                rel_rows.append(["REL", f"dgen_{pk}_{ck}", "Generalization", pk, ck, "", "", "", "", "", "", "", vp.format_points(pts)])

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

    rows: List[List[object]] = [["BUILD_CLASS", export_base, diagram_title, model_pkg, str(CORE_VPP), "0", "1"]]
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


def main() -> None:
    print(f"=== Opening {CORE_VPP} & building 20 Core Module Diagrams ===", flush=True)
    vp.send_vp_job([["OPEN", str(CORE_VPP)]])
    vp.send_vp_job([["SET_EXPORT_DIR", str(CORE_OUT)]])

    selected = set(sys.argv[1:]) if len(sys.argv) > 1 else {m["id"] for m in CORE_MODULES}
    for mod in CORE_MODULES:
        if mod["id"] not in selected:
            continue
        print(f"\n=== CORE {mod['title']} ===", flush=True)
        build_core_mod_class(mod, "analysis")
        build_core_mod_class(mod, "design")
        build_core_mod_erd(mod)
        build_core_mod_layers(mod)

    vp.send_vp_job([["SAVE", str(CORE_VPP)]])
    print(f"\n=== SAVED ALL 20 CORE MODULE DIAGRAMS IN {CORE_VPP.name} ===", flush=True)


if __name__ == "__main__":
    main()
