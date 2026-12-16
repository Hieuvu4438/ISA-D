"""
Build Diagram 2: Unified Design Class Diagram (Atelier Fashion E-Commerce).
Full OO Design: <<ORM Persistable>>, <<interface>>, <<adapter>>, <<valueObject>>,
<<enumeration>>, abstract classes & operations, visibility, typed params/returns,
Generalization, Realization, Composition, Aggregation, Association, AssociationClass,
Reflexive Association, and Dependency.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict, List, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vp_engine as vp
import domain_spec as spec

EXPORT_BASE = "02-design-class-diagram"
DIAGRAM_TITLE = "V6 | 02 - Design Class Diagram"
MODEL_PKG = "V6_02_Design_Model"

ZONE_COLORS = {
    "identity":   "#AEDCF2",
    "catalogue":  "#B5E2F5",
    "inventory":  "#BBE3E8",
    "order":      "#9FD4F0",
    "payment":    "#B5D8F2",
    "fulfilment": "#BFE3ED",
    "aftersales": "#C4DDF2",
    "engagement": "#C9E4F5",
    "ai":         "#D1E3F8",
    "tech":       "#D4EFE5",  # Soft mint-teal for Technical Persistence (Session/Outbox/Inbox/Audit/Embeddings)
    "vo":         "#E8DFF7",  # Soft lavender for <<valueObject>> Money
    "pattern":    "#FDEBD0",  # Warm sand for <<interface>> & <<adapter>> Design Patterns
    "enum":       "#FFF7D6",  # Cream yellow for <<enumeration>>
}

# Clean 9-row x 10-col grid optimized to keep related clusters adjacent & minimize crossings!
GRID_POS: Dict[str, Tuple[int, int]] = {
    # Row 0: Identity Root, Security/Audit Tech, Catalogue Roots, Supplier, Enums
    "SessionToken":       (0, 0),
    "Account":            (0, 1),
    "AuditEvent":         (0, 2),
    "Category":           (0, 3),
    "Collection":         (0, 4),
    "SizeChart":          (0, 5),
    "Supplier":           (0, 6),
    "Lookbook":           (0, 7),
    "Money":              (0, 8),
    "OrderStatus":        (0, 9),

    # Row 1: Account Subclasses, Product Ancestor, Sizing, Procurement
    "Administrator":      (1, 0),
    "StaffMember":        (1, 1),
    "Customer":           (1, 2),
    "ProductMedia":       (1, 3),
    "Product":            (1, 4),
    "SizeMeasurement":    (1, 5),
    "PurchaseOrder":      (1, 6),
    "PurchaseOrderLine":  (1, 7),
    "ProductEmbedding":   (1, 8),
    "PaymentStatus":      (1, 9),

    # Row 2: Customer Direct Extensions (adjacent to Customer!), Product Subclasses, Warehouse
    "SupportTicket":      (2, 0),
    "Address":            (2, 1),
    "BodyProfile":        (2, 2),
    "ApparelGarment":     (2, 3),
    "FootwearItem":       (2, 4),
    "FashionAccessory":   (2, 5),
    "Warehouse":          (2, 6),
    "StockMovement":      (2, 7),
    "SearchIndex":        (2, 8),
    "ReturnStatus":       (2, 9),

    # Row 3: Loyalty, Wishlist, Cart, ProductVariant, InventoryBalance(AC), StockReservation, AI Eval
    "Notification":       (3, 0),
    "LoyaltyAccount":     (3, 1),
    "Cart":               (3, 2),
    "CartLine":           (3, 3),
    "ProductVariant":     (3, 4),
    "InventoryBalance":   (3, 5),
    "StockReservation":   (3, 6),
    "Wishlist":           (3, 7),
    "EvaluationRun":      (3, 8),
    "ShipmentStatus":     (3, 9),

    # Row 4: LoyaltyTx, Voucher/Redemption, Order Core, ReturnRequest/Line/Inspection
    "LoyaltyTransaction": (4, 0),
    "Voucher":            (4, 1),
    "VoucherRedemption":  (4, 2),
    "Order":              (4, 3),
    "OrderLine":          (4, 4),
    "ReturnRequest":      (4, 5),
    "ReturnLine":         (4, 6),
    "Inspection":         (4, 7),
    "AIFeedback":         (4, 8),
    "StaffRole":          (4, 9),

    # Row 5: Payment Ancestor, AddressSnapshot, Shipment/Carrier/Tracking, ReturnRemedy Ancestor, Review
    "Payment":            (5, 1),
    "AddressSnapshot":    (5, 3),
    "Shipment":           (5, 4),
    "Carrier":            (5, 5),
    "TrackingEvent":      (5, 6),
    "ReturnRemedy":       (5, 7),
    "Review":             (5, 8),
    "LoyaltyTier":        (5, 9),

    # Row 6: Payment Subclasses (Cols 0..3), RefundAllocation, ReturnRemedy Subclasses (Cols 6..8)
    "CardPayment":        (6, 0),
    "EWalletPayment":     (6, 1),
    "BankTransferPayment":(6, 2),
    "CashOnDelivery":     (6, 3),
    "AdviceSession":      (6, 4),
    "PolicyDocument":     (6, 5),
    "RefundRemedy":       (6, 6),
    "ExchangeRemedy":     (6, 7),
    "StoreCreditRemedy":  (6, 8),
    "RefundAllocation":   (6, 9),

    # Row 7: Durable Integration (Outbox/Inbox) & Design Pattern Interfaces
    "OutboxCommand":      (7, 0),
    "InboxEvent":         (7, 1),
    "IPaymentGateway":    (7, 3),
    "ICarrierGateway":    (7, 5),
    "IMultimodalEncoder": (7, 7),

    # Row 8: Concrete Pattern Adapters (Realizations!)
    "StripePaymentAdapter": (8, 2),
    "VnPayGatewayAdapter":  (8, 4),
    "GhnCarrierAdapter":    (8, 5),
    "ClipWhisperAdapter":   (8, 7),
}

INHERITANCE_TREES = [
    ("Account",      ["Administrator", "StaffMember", "Customer"], "S"),
    ("Product",      ["ApparelGarment", "FootwearItem", "FashionAccessory"], "S"),
    ("Payment",      ["CardPayment", "EWalletPayment", "BankTransferPayment", "CashOnDelivery"], "S"),
    ("ReturnRemedy", ["RefundRemedy", "ExchangeRemedy", "StoreCreditRemedy"], "S"),
]

REALIZATION_TREES = [
    ("IPaymentGateway",    ["StripePaymentAdapter", "VnPayGatewayAdapter"], "S"),
    ("ICarrierGateway",    ["GhnCarrierAdapter"], "S"),
    ("IMultimodalEncoder", ["ClipWhisperAdapter"], "S"),
]

# Reuse core semantic relationships + add design-phase technical & dependency links
import build_01_analysis as m1

DESIGN_EXTRA_RELS = [
    # Technical persistence associations
    ("d_acc_sess",   "Association", "Account",        "SessionToken",       "authenticates", "account",  "sessions",   "1",    "0..*", "to", ""),
    ("d_acc_audit",  "Association", "Account",        "AuditEvent",         "triggers",      "actor",    "audits",     "0..1", "0..*", "to", ""),
    ("d_prod_emb",   "Composition", "Product",        "ProductEmbedding",   "indexed by",    "product",  "embeddings", "1",    "0..*", "to", ""),
    ("d_idx_emb",    "Association", "SearchIndex",    "ProductEmbedding",   "contains",      "index",    "vectors",    "1",    "0..*", "to", ""),
    ("d_idx_eval",   "Association", "SearchIndex",    "EvaluationRun",      "benchmarked by","index",    "runs",       "1",    "0..*", "to", ""),

    # Architectural Dependencies (<<use>>, <<dispatch>>, <<reconcile>>)
    ("d_out_pay",    "Dependency",  "OutboxCommand",  "IPaymentGateway",    "", "", "", "", "", "", "dispatch"),
    ("d_out_car",    "Dependency",  "OutboxCommand",  "ICarrierGateway",    "", "", "", "", "", "", "dispatch"),
    ("d_inb_pay",    "Dependency",  "InboxEvent",     "Payment",            "", "", "", "", "", "", "reconcile"),
    ("d_pay_gw",     "Dependency",  "Payment",        "IPaymentGateway",    "", "", "", "", "", "", "use"),
    ("d_shp_gw",     "Dependency",  "Shipment",       "ICarrierGateway",    "", "", "", "", "", "", "use"),
    ("d_idx_enc",    "Dependency",  "SearchIndex",    "IMultimodalEncoder", "", "", "", "", "", "", "use"),
    ("d_ord_money",  "Dependency",  "Order",          "Money",              "", "", "", "", "", "", "use"),
]


def build_rows(
    boxes: Dict[str, vp.Box],
    routed_rels: Dict[str, List[Tuple[int, int]]],
    assoc_cls_pts: Dict[str, List[Tuple[int, int]]],
    measure_only: bool = False,
) -> List[List[object]]:
    save_path = "" if measure_only else str(vp.V6_VPP)
    rows: List[List[object]] = [
        ["BUILD_CLASS", EXPORT_BASE, DIAGRAM_TITLE, MODEL_PKG, save_path, "1" if measure_only else "0", "1"]
    ]
    dom_map = {c["key"]: c for c in spec.DOMAIN_CLASSES}
    ext_map = {c["key"]: c for c in spec.DESIGN_EXTRA_CLASSES}

    for key in GRID_POS:
        b = boxes[key]
        if key in spec.ENUMS:
            rows.append(["CLS", key, key, b.x, b.y, b.w, b.h, "", "0", "enumeration", ZONE_COLORS["enum"], "0"])
            for lit in spec.ENUMS[key]:
                rows.append(["ENUM", key, lit])
        elif key in dom_map:
            c = dom_map[key]
            color = ZONE_COLORS.get(c["zone"], "#AEDCF2")
            stereos = "ORM Persistable" if c["orm"] else ""
            rows.append(["CLS", key, c["name"], b.x, b.y, b.w, b.h, "", "1" if c["abstract"] else "0", stereos, color, "0"])
            for vis, aname, atype in c["design_attrs"]:
                rows.append(["ATTR", key, vis, aname, atype, "", "0", "0"])
            for vis, oname, ret, params, is_abs in c["design_ops"]:
                rows.append(["OP", key, vis, oname, ret, params, "1" if is_abs else "0", "0"])
        elif key in ext_map:
            c = ext_map[key]
            color = ZONE_COLORS.get(c["zone"], "#D4EFE5")
            stereos = ",".join(c["stereos"])
            rows.append(["CLS", key, c["name"], b.x, b.y, b.w, b.h, "", "1" if c["abstract"] else "0", stereos, color, "0"])
            for vis, aname, atype in c["attrs"]:
                rows.append(["ATTR", key, vis, aname, atype, "", "0", "0"])
            for vis, oname, ret, params, is_abs in c["ops"]:
                rows.append(["OP", key, vis, oname, ret, params, "1" if is_abs else "0", "0"])

    if not measure_only:
        for pkey, children, _ in INHERITANCE_TREES:
            for ck in children:
                rk = f"gen_{pkey}_{ck}"
                rows.append(["REL", rk, "Generalization", pkey, ck, "", "", "", "", "", "", "", vp.format_points(routed_rels[rk])])

        for ikey, impls, _ in REALIZATION_TREES:
            for ck in impls:
                rk = f"real_{ikey}_{ck}"
                rows.append(["REL", rk, "Realization", ikey, ck, "", "", "", "", "", "", "", vp.format_points(routed_rels[rk])])

        for r in m1.RELATIONSHIPS:
            rk, kind, fk, tk, label, fr, tr, fm, tm, nav = r
            # Keep role names crisp on Design/ORM diagram without piling up on high-degree Customer/ProductVariant hubs
            show_fr = "" if fk in ("Customer", "Order", "ProductVariant") and rk != "r_cat_self" else fr
            show_tr = tr
            rows.append(["REL", rk, kind, fk, tk, label, show_fr, show_tr, fm, tm, nav, "", vp.format_points(routed_rels[rk])])

        for r in DESIGN_EXTRA_RELS:
            rk, kind, fk, tk, label, fr, tr, fm, tm, nav, stereo = r
            rows.append(["REL", rk, kind, fk, tk, label, fr, tr, fm, tm, nav, stereo, vp.format_points(routed_rels[rk])])

        for ack, base_rk, cls_key in m1.ASSOC_CLASSES:
            rows.append(["REL", ack, "AssociationClass", base_rk, cls_key, "", "", "", "", "", "", "", vp.format_points(assoc_cls_pts.get(ack, []))])

    return rows


def compute_grid_boxes(measured: Dict[str, Tuple[int, int]], col_gap: int = 175, row_gap: int = 135):
    max_r = max(r for r, _ in GRID_POS.values()) + 1
    max_c = max(c for _, c in GRID_POS.values()) + 1
    col_w = [200] * max_c
    row_h = [100] * max_r
    padded: Dict[str, Tuple[int, int]] = {}
    for k, (r, c) in GRID_POS.items():
        mw, mh = measured.get(k, (240, 150))
        w = max(185, mw + 26)
        h = max(85, mh + 18)
        padded[k] = (w, h)
        col_w[c] = max(col_w[c], w)
        row_h[r] = max(row_h[r], h)

    margin_x, margin_y = 130, 110
    col_x = [margin_x]
    for c in range(max_c - 1):
        col_x.append(col_x[-1] + col_w[c] + col_gap)
    row_y = [margin_y]
    for r in range(max_r - 1):
        row_y.append(row_y[-1] + row_h[r] + row_gap)

    boxes: Dict[str, vp.Box] = {}
    for k, (r, c) in GRID_POS.items():
        w, h = padded[k]
        x = col_x[c] + (col_w[c] - w) // 2
        y = row_y[r] + (row_h[r] - h) // 2
        boxes[k] = vp.Box(k, x, y, w, h)

    x_channels = [margin_x // 2]
    for c in range(max_c - 1):
        x_channels.append(col_x[c] + col_w[c] + col_gap // 2)
    x_channels.append(col_x[-1] + col_w[-1] + margin_x // 2)

    y_channels = [margin_y // 2]
    for r in range(max_r - 1):
        y_channels.append(row_y[r] + row_h[r] + row_gap // 2)
    y_channels.append(row_y[-1] + row_h[-1] + margin_y // 2)
    return boxes, x_channels, y_channels


def main():
    print(f"=== Building {DIAGRAM_TITLE} ===", flush=True)
    seen = {}
    for k, rc in GRID_POS.items():
        if rc in seen:
            raise ValueError(f"Duplicate grid cell {rc}: {seen[rc]} and {k}")
        seen[rc] = k

    dummy = {k: vp.Box(k, 50 + (i % 10) * 300, 50 + (i // 10) * 240, 260, 160) for i, k in enumerate(GRID_POS)}
    print("Pass 1: Native VP size measurement...", flush=True)
    print(" ", vp.send_vp_job(build_rows(dummy, {}, {}, measure_only=True)), flush=True)
    measured = vp.read_measured(EXPORT_BASE)
    print(f"  Measured {len(measured)} classifiers.", flush=True)

    boxes, x_ch, y_ch = compute_grid_boxes(measured, col_gap=180, row_gap=135)
    router = vp.OrthogonalRouter(boxes, x_ch, y_ch, box_pad=12, stub_len=24)

    routed: Dict[str, List[Tuple[int, int]]] = {}
    audit_map: Dict[str, Tuple[str, str, List[Tuple[int, int]]]] = {}

    for pkey, children, side in INHERITANCE_TREES:
        bus = router.route_tree_bus(pkey, children, parent_side=side)
        for ck, pts in bus.items():
            rk = f"gen_{pkey}_{ck}"
            routed[rk] = pts
            audit_map[rk] = (pkey, ck, pts)

    for ikey, impls, side in REALIZATION_TREES:
        bus = router.route_tree_bus(ikey, impls, parent_side=side)
        for ck, pts in bus.items():
            rk = f"real_{ikey}_{ck}"
            routed[rk] = pts
            audit_map[rk] = (ikey, ck, pts)

    edge_dicts = []
    for r in m1.RELATIONSHIPS:
        e = {"key": r[0], "from": r[2], "to": r[3]}
        if r[0] == "r_var_wh":
            e["from_side"], e["to_side"] = "N", "W"
        elif r[0] == "r_cust_vouch":
            e["from_side"], e["to_side"] = "S", "E"
        elif r[0] in ("r_cust_tkt", "r_cust_noti"):
            e["from_side"], e["to_side"] = "W", "N"
        elif r[0] == "r_cust_wish":
            e["from_side"], e["to_side"] = "E", "N"
        edge_dicts.append(e)
    for r in DESIGN_EXTRA_RELS:
        edge_dicts.append({"key": r[0], "from": r[2], "to": r[3]})

    vp.assign_spread_ratios(edge_dicts, boxes)
    edge_dicts.sort(key=lambda e: abs(boxes[e["from"]].cx - boxes[e["to"]].cx) + abs(boxes[e["from"]].cy - boxes[e["to"]].cy))

    for e in edge_dicts:
        rk, fk, tk = e["key"], e["from"], e["to"]
        pts = router.route_self_loop(fk) if fk == tk else router.route_edge(fk, tk, e["from_side"], e["to_side"], e["from_ratio"], e["to_ratio"])
        routed[rk] = pts
        audit_map[rk] = (fk, tk, pts)

    assoc_cls_pts: Dict[str, List[Tuple[int, int]]] = {}
    for ack, base_rk, cls_key in m1.ASSOC_CLASSES:
        base_pts = routed[base_rk]
        cb = boxes[cls_key]
        best_mid = min(
            [((a[0] + b[0]) // 2, (a[1] + b[1]) // 2) for a, b in zip(base_pts, base_pts[1:])],
            key=lambda m: abs(m[0] - cb.cx) + abs(m[1] - cb.cy),
        )
        mx, my = best_mid
        if abs(my - cb.top) <= abs(mx - cb.left) and my <= cb.top:
            stem = vp.simplify_orthogonal([(mx, my), (cb.cx, my), (cb.cx, cb.top)])
        elif my >= cb.bottom:
            stem = vp.simplify_orthogonal([(mx, my), (cb.cx, my), (cb.cx, cb.bottom)])
        else:
            tx = cb.left if mx < cb.cx else cb.right
            stem = vp.simplify_orthogonal([(mx, my), (tx, my), (tx, cb.cy)])
        assoc_cls_pts[ack] = stem

    stats = vp.audit_routes(boxes, audit_map)
    print("  Layout audit:", stats, flush=True)
    if stats["box_overlaps"]:
        raise RuntimeError(f"Box overlaps detected: {stats['box_overlaps']}")

    print("Pass 2: Rendering & exporting in Visual Paradigm...", flush=True)
    print(" ", vp.send_vp_job(build_rows(boxes, routed, assoc_cls_pts, measure_only=False)), flush=True)


if __name__ == "__main__":
    main()
