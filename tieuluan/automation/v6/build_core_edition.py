"""
Build Thesis-Ready Core Edition (4 Compact, Complete, Publication-Grade Diagrams)
in a completely separate Visual Paradigm project:
  - D:/PROJECTS/ISA-D/tieuluan/diagrams/AtelierFashion_V6_Core.vpp
  - Exports moved cleanly to D:/PROJECTS/ISA-D/tieuluan/diagrams/v6-core/

Does NOT modify AtelierFashion_V6.vpp or tieuluan/diagrams/v6/ in any way.
Uses 100% Visual Paradigm native default colors (classic blue UML, classic orange ERD).
"""
from __future__ import annotations

import shutil
import sqlite3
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

CORE_VPP = vp.ROOT / "diagrams" / "AtelierFashion_V6_Core.vpp"
CORE_OUT_DIR = vp.ROOT / "diagrams" / "v6-core"

# ---------------------------------------------------------------------------
# 1. CORE ANALYSIS CLASS DIAGRAM (28 Domain Classes + 4 Enums = 32 Classifiers)
# ---------------------------------------------------------------------------
CORE_ANALYSIS_GRID: Dict[str, Tuple[int, int]] = {
    # Row 0: Roots & Ancestors
    "Account":          (0, 1),
    "Category":         (0, 2),
    "Collection":       (0, 3),
    "SizeChart":        (0, 4),
    "OrderStatus":      (0, 5),

    # Row 1: Account Subclasses, Product Ancestor, Sizing
    "Administrator":    (1, 0),
    "StaffMember":      (1, 1),
    "Customer":         (1, 2),
    "Product":          (1, 3),
    "SizeMeasurement":  (1, 4),
    "PaymentStatus":    (1, 5),

    # Row 2: Customer Address, Cart, Product Subclasses
    "Address":          (2, 0),
    "Cart":             (2, 1),
    "CartLine":         (2, 2),
    "ApparelGarment":   (2, 3),
    "FootwearItem":     (2, 4),
    "FashionAccessory": (2, 5),

    # Row 3: Voucher + Redemption(AC), Order Core, Variant + Inventory(AC) + Warehouse
    "Voucher":          (3, 0),
    "VoucherRedemption":(3, 1),
    "Order":            (3, 2),
    "OrderLine":        (3, 3),
    "ProductVariant":   (3, 4),
    "Warehouse":        (3, 5),

    # Row 4: Payment Ancestor, AddressSnapshot, Fulfilment, ReturnRequest/Line, InventoryBalance(AC)
    "Payment":          (4, 1),
    "AddressSnapshot":  (4, 2),
    "Shipment":         (4, 3),
    "ReturnRequest":    (4, 4),
    "InventoryBalance": (4, 5),

    # Row 5: Payment Subclasses, TrackingEvent, ReturnLine, Inspection, StockReservation
    "CardPayment":      (5, 0),
    "EWalletPayment":   (5, 1),
    "CashOnDelivery":   (5, 2),
    "TrackingEvent":    (5, 3),
    "ReturnLine":       (5, 4),
    "Inspection":       (5, 5),

    # Row 6: AI & Review, ReturnRemedy Tree, Remaining Enums
    "PolicyDocument":   (6, 0),
    "SearchIndex":      (6, 1),
    "Review":           (6, 2),
    "StockReservation": (6, 3),
    "ReturnRemedy":     (6, 4),
    "ReturnStatus":     (6, 5),

    # Row 7: ReturnRemedy Subclasses & StaffRole Enum
    "RefundRemedy":     (7, 3),
    "ExchangeRemedy":   (7, 4),
    "StaffRole":        (7, 5),
}
# Wait: refine Rows 3..7 into a super-tight, ultra-clean 6-row x 6-col (or 7-row x 6-col) grid so InventoryBalance sits RIGHT between ProductVariant & Warehouse!
CORE_ANALYSIS_GRID = {
    # Row 0: Roots & Ancestors
    "Account":          (0, 1),
    "Category":         (0, 3),
    "Collection":       (0, 4),
    "SizeChart":        (0, 5),
    "OrderStatus":      (0, 6),

    # Row 1: Account Subclasses, Product Ancestor, Sizing
    "Administrator":    (1, 0),
    "StaffMember":      (1, 1),
    "Customer":         (1, 2),
    "Product":          (1, 4),
    "SizeMeasurement":  (1, 5),
    "PaymentStatus":    (1, 6),

    # Row 2: Address, Cart/CartLine, Product Subclasses
    "Address":          (2, 0),
    "Cart":             (2, 1),
    "CartLine":         (2, 2),
    "ApparelGarment":   (2, 3),
    "FootwearItem":     (2, 4),
    "FashionAccessory": (2, 5),
    "ReturnStatus":     (2, 6),

    # Row 3: Voucher + Redemption(AC), Order Core, ProductVariant, InventoryBalance(AC), Warehouse
    "Voucher":          (3, 0),
    "VoucherRedemption":(3, 1),
    "Order":            (3, 2),
    "OrderLine":        (3, 3),
    "ProductVariant":   (3, 4),
    "InventoryBalance": (3, 5),
    "Warehouse":        (3, 6),

    # Row 4: Payment Ancestor, AddressSnapshot, Shipment/Tracking, ReturnRequest/Line, StockReservation
    "Payment":          (4, 1),
    "AddressSnapshot":  (4, 2),
    "Shipment":         (4, 3),
    "ReturnRequest":    (4, 4),
    "ReturnLine":       (4, 5),
    "StockReservation": (4, 6),

    # Row 5: Payment Subclasses, TrackingEvent, ReturnRemedy Ancestor, Inspection, Review
    "CardPayment":      (5, 0),
    "EWalletPayment":   (5, 1),
    "CashOnDelivery":   (5, 2),
    "TrackingEvent":    (5, 3),
    "ReturnRemedy":     (5, 4),
    "Inspection":       (5, 5),
    "Review":           (5, 6),

    # Row 6: AI Core & ReturnRemedy Subclasses & StaffRole Enum
    "PolicyDocument":   (6, 0),
    "SearchIndex":      (6, 1),
    "RefundRemedy":     (6, 3),
    "ExchangeRemedy":   (6, 4),
    "StaffRole":        (6, 6),
}

# ---------------------------------------------------------------------------
# 2. CORE DESIGN CLASS DIAGRAM (30 <<ORM Persistable>> + VO + 2 Interfaces + 3 Adapters + 4 Enums = 40 Classifiers)
# ---------------------------------------------------------------------------
CORE_DESIGN_GRID: Dict[str, Tuple[int, int]] = {
    # Row 0: SessionToken, Account Root, Catalogue Roots, Money VO, Enums
    "SessionToken":        (0, 0),
    "Account":             (0, 1),
    "Category":            (0, 3),
    "Collection":          (0, 4),
    "SizeChart":           (0, 5),
    "Money":               (0, 6),
    "OrderStatus":         (0, 7),

    # Row 1: Account Subclasses, Product Ancestor, Sizing
    "Administrator":       (1, 0),
    "StaffMember":         (1, 1),
    "Customer":            (1, 2),
    "Product":             (1, 4),
    "SizeMeasurement":     (1, 5),
    "SearchIndex":         (1, 6),
    "PaymentStatus":       (1, 7),

    # Row 2: Address, Cart/CartLine, Product Subclasses, PolicyDocument
    "Address":             (2, 0),
    "Cart":                (2, 1),
    "CartLine":            (2, 2),
    "ApparelGarment":      (2, 3),
    "FootwearItem":        (2, 4),
    "FashionAccessory":    (2, 5),
    "PolicyDocument":      (2, 6),
    "ReturnStatus":        (2, 7),

    # Row 3: Voucher + Redemption(AC), Order Core, ProductVariant, InventoryBalance(AC), Warehouse
    "Voucher":             (3, 0),
    "VoucherRedemption":   (3, 1),
    "Order":               (3, 2),
    "OrderLine":           (3, 3),
    "ProductVariant":      (3, 4),
    "InventoryBalance":    (3, 5),
    "Warehouse":           (3, 6),
    "StaffRole":           (3, 7),

    # Row 4: Payment Ancestor, AddressSnapshot, Shipment, ReturnRequest/Line, StockReservation
    "OutboxCommand":       (4, 0),
    "Payment":             (4, 1),
    "AddressSnapshot":     (4, 2),
    "Shipment":            (4, 3),
    "ReturnRequest":       (4, 4),
    "ReturnLine":          (4, 5),
    "StockReservation":    (4, 6),
    "Review":              (4, 7),

    # Row 5: Payment Subclasses, TrackingEvent, ReturnRemedy Ancestor, Inspection
    "CardPayment":         (5, 0),
    "EWalletPayment":      (5, 1),
    "CashOnDelivery":      (5, 2),
    "TrackingEvent":       (5, 3),
    "ReturnRemedy":        (5, 4),
    "Inspection":          (5, 5),
    "IMultimodalEncoder":  (5, 6),

    # Row 6: Interfaces/Adapters & ReturnRemedy Subclasses
    "IPaymentGateway":     (6, 1),
    "RefundRemedy":        (6, 3),
    "ExchangeRemedy":      (6, 4),
    "ClipWhisperAdapter":  (6, 6),

    # Row 7: Payment Adapters
    "StripePaymentAdapter":(7, 0),
    "VnPayGatewayAdapter": (7, 2),
}

# ---------------------------------------------------------------------------
# 3. CORE DATA MODEL ERD (31 Native Orange Tables in 3NF)
# ---------------------------------------------------------------------------
CORE_ERD_GRID: Dict[str, Tuple[int, int]] = {
    # Row 0: SessionToken, Account Root, Catalogue Roots + CollectionProduct
    "SessionToken":     (0, 0),
    "Account":          (0, 1),
    "Category":         (0, 2),
    "Collection":       (0, 3),
    "CollectionProduct":(0, 4),
    "SizeChart":        (0, 5),

    # Row 1: Account Subtypes, Product Root, SizeMeasurement
    "Administrator":    (1, 0),
    "StaffMember":      (1, 1),
    "Customer":         (1, 2),
    "Product":          (1, 4),
    "SizeMeasurement":  (1, 5),

    # Row 2: Address, Cart/CartLine, Product Subtypes
    "Address":          (2, 0),
    "Cart":             (2, 1),
    "CartLine":         (2, 2),
    "ApparelGarment":   (2, 3),
    "FootwearItem":     (2, 4),
    "FashionAccessory": (2, 5),

    # Row 3: Voucher + Redemption, Orders Core, ProductVariant, InventoryBalance, Warehouse
    "Voucher":          (3, 0),
    "VoucherRedemption":(3, 1),
    "Orders":           (3, 2),
    "OrderLine":        (3, 3),
    "ProductVariant":   (3, 4),
    "InventoryBalance": (3, 5),
    "Warehouse":        (3, 6),

    # Row 4: OutboxCommand, Payment Root, AddressSnapshot, Shipment, ReturnRequest, ReturnLine, StockReservation
    "OutboxCommand":    (4, 0),
    "Payment":          (4, 1),
    "AddressSnapshot":  (4, 2),
    "Shipment":         (4, 3),
    "ReturnRequest":    (4, 4),
    "ReturnLine":       (4, 5),
    "StockReservation": (4, 6),

    # Row 5: Payment Subtypes, TrackingEvent, ReturnRemedy Root, Inspection, Review
    "CardPayment":      (5, 0),
    "EWalletPayment":   (5, 1),
    "CashOnDelivery":   (5, 2),
    "TrackingEvent":    (5, 3),
    "ReturnRemedy":     (5, 4),
    "Inspection":       (5, 5),
    "Review":           (5, 6),

    # Row 6: AI Tables & ReturnRemedy Subtypes
    "PolicyDocument":   (6, 0),
    "SearchIndex":      (6, 1),
    "RefundRemedy":     (6, 3),
    "ExchangeRemedy":   (6, 4),
}


def compute_grid(grid: Dict[str, Tuple[int, int]], measured: Dict[str, Tuple[int, int]], col_gap: int, row_gap: int, extra_w: int):
    max_r = max(r for r, _ in grid.values()) + 1
    max_c = max(c for _, c in grid.values()) + 1
    col_w = [185] * max_c
    row_h = [88] * max_r
    padded: Dict[str, Tuple[int, int]] = {}
    for k, (r, c) in grid.items():
        mw, mh = measured.get(k, (220, 130))
        w, h = max(180, mw + extra_w), max(84, mh + 18)
        padded[k] = (w, h)
        col_w[c] = max(col_w[c], w)
        row_h[r] = max(row_h[r], h)

    margin_x, margin_y = 130, 100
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


def build_core_class(mode: str) -> str:
    is_design = (mode == "design")
    grid = CORE_DESIGN_GRID if is_design else CORE_ANALYSIS_GRID
    nodes: Set[str] = set(grid.keys())
    export_base = "core-02-design-class-diagram" if is_design else "core-01-analysis-class-diagram"
    diagram_title = "Core | 02 - Design Class Diagram" if is_design else "Core | 01 - Analysis Class Diagram"
    model_pkg = "Core_02_Design_Model" if is_design else "Core_01_Analysis_Model"

    print(f"=== Building {diagram_title} ({len(nodes)} classifiers) ===", flush=True)
    dom_map = {c["key"]: c for c in spec.DOMAIN_CLASSES}
    ext_map = {c["key"]: c for c in spec.DESIGN_EXTRA_CLASSES}

    inh_trees = [(p, [c for c in ch if c in nodes], s) for p, ch, s in b1.INHERITANCE_TREES if p in nodes and any(c in nodes for c in ch)]
    real_trees = [(p, [c for c in ch if c in nodes], s) for p, ch, s in b2.REALIZATION_TREES if is_design and p in nodes and any(c in nodes for c in ch)]
    rels = [r for r in b1.RELATIONSHIPS if r[2] in nodes and r[3] in nodes]
    extra_rels = [r for r in b2.DESIGN_EXTRA_RELS if is_design and r[2] in nodes and r[3] in nodes]
    rel_keys = {r[0] for r in rels}
    assoc_classes = [ac for ac in b1.ASSOC_CLASSES if ac[1] in rel_keys and ac[2] in nodes]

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

    dummy = {k: vp.Box(k, 50 + (i % 7) * 280, 50 + (i // 7) * 220, 240, 140) for i, k in enumerate(grid)}
    vp.send_vp_job(make_rows(dummy, {}, {}, True))
    measured = vp.read_measured(export_base)

    boxes, x_ch, y_ch = compute_grid(grid, measured, col_gap=165, row_gap=125, extra_w=26)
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
            e["from_side"], e["to_side"] = "W", "N"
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
    print(f"  audit: overlaps={len(stats['box_overlaps'])}, box_hits={len(stats['edge_box_collisions'])}, crossings={stats['orthogonal_crossings']}", flush=True)
    if stats["box_overlaps"]:
        raise RuntimeError(f"Overlaps in {export_base}: {stats['box_overlaps']}")
    vp.send_vp_job(make_rows(boxes, routed, ac_pts, False))
    return export_base


def build_core_erd() -> str:
    grid = CORE_ERD_GRID
    nodes = set(grid.keys())
    export_base = "core-03-data-model-erd"
    diagram_title = "Core | 03 - Data Model (ERD)"
    model_pkg = "Core_03_Data_Model_ERD"
    print(f"=== Building {diagram_title} ({len(nodes)} orange tables) ===", flush=True)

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
                # Omit CarrierID from Shipment in Core Edition since Carrier table is omitted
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

    dummy = {k: vp.Box(k, 50 + (i % 7) * 290, 50 + (i // 7) * 230, 250, 150) for i, k in enumerate(grid)}
    vp.send_vp_job(make_rows(dummy, {}, True))
    measured = vp.read_measured(export_base)

    boxes, x_ch, y_ch = compute_grid(grid, measured, col_gap=165, row_gap=125, extra_w=44)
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
    print(f"  audit: overlaps={len(stats['box_overlaps'])}, box_hits={len(stats['edge_box_collisions'])}, crossings={stats['orthogonal_crossings']}", flush=True)
    if stats["box_overlaps"]:
        raise RuntimeError(f"Overlaps in {export_base}: {stats['box_overlaps']}")
    vp.send_vp_job(make_rows(boxes, routed, False))
    return export_base


def build_core_layers() -> str:
    export_base = "core-04-layer-diagram"
    diagram_title = "Core | 04 - Layered Architecture Diagram"
    model_pkg = "Core_04_Layered_Architecture"
    print(f"=== Building {diagram_title} (6 aligned columns x 5 layers) ===", flush=True)

    # 6 balanced core columns: Auth(0), Catalogue(1), Checkout/Cart(3), Payment(4), Warehouse/Return(5->7), AI(9)
    # Use clean 6-column slice directly from b4
    selected_cols = [0, 1, 3, 4, 7, 9]
    # Ports: IAccountRepository(0), ICatalogueRepository(1), ICartOrderRepository(2), IUnitOfWork(3), IPaymentGateway(4), IMultimodalSearchEngine(9)
    port_cols = [0, 1, 2, 3, 4, 9]

    l1 = [b4.L1_CONTROLLERS[c] for c in selected_cols]
    l2 = [b4.L2_SERVICES[c] for c in selected_cols]
    l3 = [b4.L3_PORTS[c] for c in port_cols]
    l4 = [b4.L4_ADAPTERS[c] for c in port_cols]

    dto_map = {d[0]: d for d in b4.L5_DTOS}
    dtos = [dto_map[k] for k in ["Principal", "CheckoutQuoteDTO", "PlaceOrderCommand", "SearchQueryDTO"]]

    dom_rows = [
        [("dom_Account", "Account", True, "ORM Persistable"), ("dom_Address", "Address", False, "ORM Persistable"),
         ("dom_Category", "Category", False, "ORM Persistable"), ("dom_Product", "Product", True, "ORM Persistable"),
         ("dom_ProductVariant", "ProductVariant", False, "ORM Persistable"), ("dom_Warehouse", "Warehouse", False, "ORM Persistable"),
         ("dom_Order", "Order", False, "ORM Persistable")],
        [("dom_Customer", "Customer", False, "ORM Persistable"), ("dom_StaffMember", "StaffMember", False, "ORM Persistable"),
         ("dom_Administrator", "Administrator", False, "ORM Persistable"), ("dom_ApparelGarment", "ApparelGarment", False, "ORM Persistable"),
         ("dom_FootwearItem", "FootwearItem", False, "ORM Persistable"), ("dom_FashionAccessory", "FashionAccessory", False, "ORM Persistable"),
         ("dom_InventoryBalance", "InventoryBalance", False, "ORM Persistable")],
        [("dom_Cart", "Cart", False, "ORM Persistable"), ("dom_Voucher", "Voucher", False, "ORM Persistable"),
         ("dom_OrderLine", "OrderLine", False, "ORM Persistable"), ("dom_Payment", "Payment", True, "ORM Persistable"),
         ("dom_Shipment", "Shipment", False, "ORM Persistable"), ("dom_ReturnRequest", "ReturnRequest", False, "ORM Persistable"),
         ("dom_ReturnRemedy", "ReturnRemedy", True, "ORM Persistable")],
        [("dom_Money", "Money", False, "valueObject"), ("dom_CardPayment", "CardPayment", False, "ORM Persistable"),
         ("dom_EWalletPayment", "EWalletPayment", False, "ORM Persistable"), ("dom_CashOnDelivery", "CashOnDelivery", False, "ORM Persistable"),
         ("dom_Review", "Review", False, "ORM Persistable"), ("dom_RefundRemedy", "RefundRemedy", False, "ORM Persistable"),
         ("dom_ExchangeRemedy", "ExchangeRemedy", False, "ORM Persistable")],
    ]
    dom_inh = [
        ("dom_Account",      ["dom_Customer", "dom_StaffMember", "dom_Administrator"], "S"),
        ("dom_Product",      ["dom_ApparelGarment", "dom_FootwearItem", "dom_FashionAccessory"], "S"),
        ("dom_Payment",      ["dom_CardPayment", "dom_EWalletPayment", "dom_CashOnDelivery"], "S"),
        ("dom_ReturnRemedy", ["dom_RefundRemedy", "dom_ExchangeRemedy"], "S"),
    ]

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

    n_cols = 6
    col_gap = 48
    pkg_pad_x, pkg_header_h, pkg_pad_bot = 38, 54, 32
    layer_gaps = [100, 165, 100, 95]

    col_w = [230] * n_cols
    layer_lists = [l1, l2, l3, l4]
    layer_h = [100, 100, 100, 100]
    padded: Dict[str, Tuple[int, int]] = {}
    for li, llist in enumerate(layer_lists):
        for ci, item in enumerate(llist):
            k = item[0]
            mw, mh = measured.get(k, (250, 110))
            w, h = max(220, mw + 22), max(84, mh + 14)
            padded[k] = (w, h)
            col_w[ci] = max(col_w[ci], w)
            layer_h[li] = max(layer_h[li], h)

    outer_margin_x, outer_margin_y = 150, 65
    col_x = [outer_margin_x + pkg_pad_x]
    for c in range(n_cols - 1):
        col_x.append(col_x[-1] + col_w[c] + col_gap)
    full_pkg_w = (col_x[-1] + col_w[-1] + pkg_pad_x) - outer_margin_x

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
        for ci, item in enumerate(llist):
            k = item[0]
            w, h = padded[k]
            cls_boxes[k] = vp.Box(k, col_x[ci] + (col_w[ci] - w) // 2, cur_y + pkg_header_h + (layer_h[li] - h) // 2, w, h)
        cur_y += ph + layer_gaps[li]

    # Bottom L5: DTOs (2x2) + Domain (7x4)
    dto_y0 = cur_y
    dto_col_w = [210, 210]
    dto_row_h = [86, 86]
    for idx, (k, _, _) in enumerate(dtos):
        r, c = idx // 2, idx % 2
        mw, mh = measured.get(k, (220, 96))
        w, h = max(200, mw + 22), max(84, mh + 14)
        padded[k] = (w, h)
        dto_col_w[c] = max(dto_col_w[c], w)
        dto_row_h[r] = max(dto_row_h[r], h)
    dto_gap_x, dto_gap_y = 26, 30
    dto_pkg_w = pkg_pad_x * 2 + sum(dto_col_w) + dto_gap_x
    dto_pkg_h = pkg_header_h + sum(dto_row_h) + dto_gap_y + pkg_pad_bot

    dom_gap_pkg = 50
    dom_x0 = outer_margin_x + dto_pkg_w + dom_gap_pkg
    dom_pkg_w = (outer_margin_x + full_pkg_w) - dom_x0
    dom_cols = 7
    dom_cell_gap_x = 22
    dom_cell_w = (dom_pkg_w - 2 * pkg_pad_x - (dom_cols - 1) * dom_cell_gap_x) // dom_cols
    dom_cell_h = 56
    dom_row_gaps = [66, 38, 66]
    dom_pkg_h = max(dto_pkg_h, pkg_header_h + 4 * dom_cell_h + sum(dom_row_gaps) + pkg_pad_bot + 16)
    pkg_boxes["pkg_dto"] = vp.Box("pkg_dto", outer_margin_x, dto_y0, dto_pkg_w, dom_pkg_h)
    pkg_boxes["pkg_domain"] = vp.Box("pkg_domain", dom_x0, dto_y0, dom_pkg_w, dom_pkg_h)

    dto_content_h = sum(dto_row_h) + dto_gap_y
    dy = dto_y0 + pkg_header_h + max(0, (dom_pkg_h - pkg_header_h - pkg_pad_bot - dto_content_h) // 2)
    for r in range(2):
        dx = outer_margin_x + pkg_pad_x
        for c in range(2):
            k = dtos[r * 2 + c][0]
            w, h = padded[k]
            cls_boxes[k] = vp.Box(k, dx + (dto_col_w[c] - w) // 2, dy + (dto_row_h[r] - h) // 2, w, h)
            dx += dto_col_w[c] + dto_gap_x
        dy += dto_row_h[r] + dto_gap_y

    y_cur = dto_y0 + pkg_header_h + 10
    for r, row_items in enumerate(dom_rows):
        x_cur = dom_x0 + pkg_pad_x
        for k, name, is_abs, stereo in row_items:
            cls_boxes[k] = vp.Box(k, x_cur, y_cur, dom_cell_w, dom_cell_h)
            x_cur += dom_cell_w + dom_cell_gap_x
        if r < len(dom_row_gaps):
            y_cur += dom_cell_h + dom_row_gaps[r]

    rel_rows: List[List[object]] = []
    # L1 -> L2
    for idx, (ci, si) in enumerate(zip(l1, l2)):
        fb, tb = cls_boxes[ci[0]], cls_boxes[si[0]]
        rel_rows.append(["REL", f"l12_{idx}", "Dependency", ci[0], si[0], "", "", "", "", "", "", "call",
                         vp.format_points([(fb.cx, fb.bottom), (fb.cx, tb.top)])])

    # L2 -> L3
    core_l23 = [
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
    l2_bot, l3_top = pkg_boxes["pkg_l2"].bottom, pkg_boxes["pkg_l3"].top
    corr_top, corr_bot = l2_bot + 18, l3_top - 18
    out_b: Dict[str, List[Tuple[int, int]]] = {}
    in_b: Dict[str, List[Tuple[int, int]]] = {}
    for idx, (s, p) in enumerate(core_l23):
        out_b.setdefault(s, []).append((cls_boxes[p].cx, idx))
        in_b.setdefault(p, []).append((cls_boxes[s].cx, idx))
    out_r, in_r = {}, {}
    for s, items in out_b.items():
        items.sort()
        for pos, (_, idx) in enumerate(items):
            out_r[idx] = 0.5 if len(items) == 1 else (0.22 + 0.56 * pos / (len(items) - 1))
    for p, items in in_b.items():
        items.sort()
        for pos, (_, idx) in enumerate(items):
            in_r[idx] = 0.5 if len(items) == 1 else (0.22 + 0.56 * pos / (len(items) - 1))

    cross_l23 = []
    for idx, (s, p) in enumerate(core_l23):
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

    # L4 --|> L3
    for idx, (pi, ai) in enumerate(zip(l3, l4)):
        pb, ab = cls_boxes[pi[0]], cls_boxes[ai[0]]
        rel_rows.append(["REL", f"l43_{idx}", "Realization", pi[0], ai[0], "", "", "", "", "", "", "",
                         vp.format_points([(pb.cx, pb.bottom), (pb.cx, ab.top)])])

    # Internal Domain Inheritance
    dom_router = vp.OrthogonalRouter(cls_boxes, [], [])
    for pk, ch, side in dom_inh:
        for ck, pts in dom_router.route_tree_bus(pk, ch, parent_side=side, bus_offset=28).items():
            rel_rows.append(["REL", f"dgen_{pk}_{ck}", "Generalization", pk, ck, "", "", "", "", "", "", "", vp.format_points(pts)])

    # Outer Margin Package Dependencies
    p1, p2, p3, p4 = pkg_boxes["pkg_l1"], pkg_boxes["pkg_l2"], pkg_boxes["pkg_l3"], pkg_boxes["pkg_l4"]
    pdto, pdom = pkg_boxes["pkg_dto"], pkg_boxes["pkg_domain"]
    lx1, lx2 = outer_margin_x - 45, outer_margin_x - 90
    rx1, rx2 = outer_margin_x + full_pkg_w + 45, outer_margin_x + full_pkg_w + 90
    rel_rows.append(["REL", "p_l1_dto", "Dependency", "pkg_l1", "pkg_dto", "", "", "", "", "", "", "use",
                     vp.format_points([(p1.left, p1.cy), (lx2, p1.cy), (lx2, pdto.y + int(pdto.h * 0.35)), (pdto.left, pdto.y + int(pdto.h * 0.35))])])
    rel_rows.append(["REL", "p_l2_dto", "Dependency", "pkg_l2", "pkg_dto", "", "", "", "", "", "", "create",
                     vp.format_points([(p2.left, p2.cy), (lx1, p2.cy), (lx1, pdto.y + int(pdto.h * 0.65)), (pdto.left, pdto.y + int(pdto.h * 0.65))])])
    rel_rows.append(["REL", "p_l2_dom", "Dependency", "pkg_l2", "pkg_domain", "", "", "", "", "", "", "use",
                     vp.format_points([(p2.right, p2.cy), (rx2, p2.cy), (rx2, pdom.y + int(pdom.h * 0.28)), (pdom.right, pdom.y + int(pdom.h * 0.28))])])
    rel_rows.append(["REL", "p_l3_dom", "Dependency", "pkg_l3", "pkg_domain", "", "", "", "", "", "", "use",
                     vp.format_points([(p3.right, p3.cy), (rx1, p3.cy), (rx1, pdom.y + int(pdom.h * 0.52)), (pdom.right, pdom.y + int(pdom.h * 0.52))])])
    rel_rows.append(["REL", "p_l4_dom", "Dependency", "pkg_l4", "pkg_domain", "", "", "", "", "", "", "persist",
                     vp.format_points([(p4.right, p4.cy), (rx1 - 22, p4.cy), (rx1 - 22, pdom.y + int(pdom.h * 0.76)), (pdom.right, pdom.y + int(pdom.h * 0.76))])])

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
    return export_base


def main():
    CORE_OUT_DIR.mkdir(parents=True, exist_ok=True)
    # Create brand-new clean VPP project specifically for the Thesis-Ready Core Edition!
    print(f"Creating clean VP project: {CORE_VPP}", flush=True)
    print(" ", vp.send_vp_job([["NEWPROJECT", "Atelier Fashion Ecommerce (Thesis Core)", str(CORE_VPP)]]), flush=True)

    bases = [
        build_core_class("analysis"),
        build_core_class("design"),
        build_core_erd(),
        build_core_layers(),
    ]
    print("Saving final Core VPP...", flush=True)
    print(" ", vp.send_vp_job([["SAVE", str(CORE_VPP)]]), flush=True)

    # Move exported core-* files cleanly from diagrams/v6/ to diagrams/v6-core/ so v6/ stays untouched!
    for base in bases:
        for ext in (".png", ".svg", ".pdf"):
            src = vp.OUT_DIR / f"{base}{ext}"
            dst = CORE_OUT_DIR / f"{base}{ext}"
            if src.exists():
                shutil.move(str(src), str(dst))
    print(f"Moved all 4 Core Edition exports cleanly into {CORE_OUT_DIR}", flush=True)


if __name__ == "__main__":
    main()
