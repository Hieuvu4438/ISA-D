"""
Build Diagram 1: Unified Analysis Class Diagram (Atelier Fashion E-Commerce).
Two-pass native Visual Paradigm measurement + Zone-Grid Layout + Orthogonal A* Routing.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict, List, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vp_engine as vp
import domain_spec as spec

EXPORT_BASE = "01-analysis-class-diagram"
DIAGRAM_TITLE = "V6 | 01 - Analysis Class Diagram"
MODEL_PKG = "V6_01_Analysis_Model"

# Subtle professional color palette by architectural zone (matches VP blue aesthetic with gentle visual grouping)
ZONE_COLORS = {
    "identity":   "#AEDCF2",  # Sky blue
    "catalogue":  "#B5E2F5",  # Crisp cyan-blue
    "inventory":  "#BBE3E8",  # Soft teal-blue
    "order":      "#9FD4F0",  # Core commerce blue
    "payment":    "#B5D8F2",  # Steel sky blue
    "fulfilment": "#BFE3ED",  # Pale aqua
    "aftersales": "#C4DDF2",  # Periwinkle sky
    "engagement": "#C9E4F5",  # Light azure
    "ai":         "#D1E3F8",  # Soft indigo-sky
    "enum":       "#FFF7D6",  # Warm cream for <<enumeration>>
}

# Exact (row, col) grid coordinates for every classifier (8 rows x 8 cols)
GRID_POS: Dict[str, Tuple[int, int]] = {
    # Row 0: Roots & Ancestors
    "Account":            (0, 1),
    "Category":           (0, 3),
    "Collection":         (0, 4),
    "SizeChart":          (0, 5),
    "Supplier":           (0, 6),
    "OrderStatus":        (0, 7),

    # Row 1: Account Subclasses, Product Ancestor, Sizing, Procurement
    "Administrator":      (1, 0),
    "StaffMember":        (1, 1),
    "Customer":           (1, 2),
    "ProductMedia":       (1, 3),
    "Product":            (1, 4),
    "SizeMeasurement":    (1, 5),
    "PurchaseOrder":      (1, 6),
    "PaymentStatus":      (1, 7),

    # Row 2: Customer Profile/CRM, Product Subclasses, Lookbook, PO Line
    "BodyProfile":        (2, 0),
    "Address":            (2, 1),
    "Wishlist":           (2, 2),
    "ApparelGarment":     (2, 3),
    "FootwearItem":       (2, 4),
    "FashionAccessory":   (2, 5),
    "PurchaseOrderLine":  (2, 6),
    "ReturnStatus":       (2, 7),

    # Row 3: Loyalty, Cart, ProductVariant, Inventory Association Class, Warehouse
    "LoyaltyAccount":     (3, 0),
    "LoyaltyTransaction": (3, 1),
    "Cart":               (3, 2),
    "CartLine":           (3, 3),
    "ProductVariant":     (3, 4),
    "InventoryBalance":   (3, 5),
    "Warehouse":          (3, 6),
    "ShipmentStatus":     (3, 7),

    # Row 4: Notifications, Voucher, Order Core, Stock Ops
    "Notification":       (4, 0),
    "Voucher":            (4, 1),
    "Order":              (4, 2),
    "OrderLine":          (4, 3),
    "Lookbook":           (4, 4),
    "StockReservation":   (4, 5),
    "StockMovement":      (4, 6),
    "StaffRole":          (4, 7),

    # Row 5: Support, Payment Ancestor, AddressSnapshot, Shipment, ReturnRequest, ReturnLine
    "SupportTicket":      (5, 0),
    "Payment":            (5, 1),
    "AddressSnapshot":    (5, 2),
    "Shipment":           (5, 3),
    "ReturnRequest":      (5, 4),
    "ReturnLine":         (5, 5),
    "Review":             (5, 6),
    "LoyaltyTier":        (5, 7),

    # Row 6: Payment Subclasses, Carrier, TrackingEvent, Inspection, ReturnRemedy Ancestor
    "CardPayment":        (6, 0),
    "EWalletPayment":     (6, 1),
    "BankTransferPayment":(6, 2),
    "CashOnDelivery":     (6, 3),
    "Carrier":            (6, 4),
    "TrackingEvent":      (6, 5),
    "Inspection":         (6, 6),
    "ReturnRemedy":       (6, 7),

    # Row 7: VoucherRedemption, AI Advisory & Discovery, RefundAllocation, ReturnRemedy Subclasses
    "PolicyDocument":     (7, 0),
    "AdviceSession":      (7, 1),
    "SearchIndex":        (7, 2),
    "AIFeedback":         (7, 3),
    "RefundAllocation":   (7, 4),
    "RefundRemedy":       (7, 5),
    "ExchangeRemedy":     (7, 6),
    "StoreCreditRemedy":  (7, 7),
}

# Note: Put VoucherRedemption right below Voucher or shift PolicyDocument so VoucherRedemption sits next to Voucher!
# Let's refine Row 4/5/7 so VoucherRedemption sits cleanly right between Customer & Voucher or Order & Voucher!
GRID_POS.update({
    "VoucherRedemption":  (4, 0),
    "Notification":       (5, 0),
    "SupportTicket":      (7, 0),
    "PolicyDocument":     (7, 1),
    "AdviceSession":      (7, 2),
    "SearchIndex":        (7, 3),
    "AIFeedback":         (7, 4),
    # Shift ReturnRemedy subclasses cleanly under ReturnRemedy (Row 6, Col 6)
    "Inspection":         (5, 6),
    "Review":             (6, 5),
    "TrackingEvent":      (6, 4),
    "Carrier":            (5, 7),
    "LoyaltyTier":        (4, 7),
    "StaffRole":          (3, 7),
    "ShipmentStatus":     (2, 7),
    "ReturnStatus":       (1, 7),
    "PaymentStatus":      (0, 7),
    # Clean dedicated bottom-right for ReturnRemedy hierarchy:
    "ReturnRemedy":       (6, 6),
    "RefundAllocation":   (6, 7),
    "RefundRemedy":       (7, 5),
    "ExchangeRemedy":     (7, 6),
    "StoreCreditRemedy":  (7, 7),
})
# Keep all 6 enums cleanly stacked in Col 7 (Rows 0..5) -> wait let's check collision on (4,7)/(5,7)/(0,7)!
# Let's make an ultra-clean 8-row x 9-col grid (Col 8 = dedicated Enumerations column!) so ZERO squeezing ever happens!
GRID_POS = {
    # Row 0: Roots & Ancestors
    "Account":            (0, 1),
    "Category":           (0, 3),
    "Collection":         (0, 4),
    "SizeChart":          (0, 5),
    "Supplier":           (0, 6),
    "Lookbook":           (0, 7),
    "OrderStatus":        (0, 8),

    # Row 1: Account Subclasses, Product Ancestor, Sizing, Procurement
    "Administrator":      (1, 0),
    "StaffMember":        (1, 1),
    "Customer":           (1, 2),
    "ProductMedia":       (1, 3),
    "Product":            (1, 4),
    "SizeMeasurement":    (1, 5),
    "PurchaseOrder":      (1, 6),
    "PurchaseOrderLine":  (1, 7),
    "PaymentStatus":      (1, 8),

    # Row 2: Customer Direct CRM, Product Subclasses, Warehouse
    "SupportTicket":      (2, 0),
    "Address":            (2, 1),
    "BodyProfile":        (2, 2),
    "ApparelGarment":     (2, 3),
    "FootwearItem":       (2, 4),
    "FashionAccessory":   (2, 5),
    "Warehouse":          (2, 6),
    "StockMovement":      (2, 7),
    "ReturnStatus":       (2, 8),

    # Row 3: Loyalty, Cart, ProductVariant, InventoryBalance (Assoc Class), StockReservation, Wishlist
    "Notification":       (3, 0),
    "LoyaltyAccount":     (3, 1),
    "Cart":               (3, 2),
    "CartLine":           (3, 3),
    "ProductVariant":     (3, 4),
    "InventoryBalance":   (3, 5),
    "StockReservation":   (3, 6),
    "Wishlist":           (3, 7),
    "ShipmentStatus":     (3, 8),

    # Row 4: LoyaltyTx, Voucher + VoucherRedemption (AC), Order Core, ReturnRequest/Line/Inspection
    "LoyaltyTransaction": (4, 0),
    "Voucher":            (4, 1),
    "VoucherRedemption":  (4, 2),
    "Order":              (4, 3),
    "OrderLine":          (4, 4),
    "ReturnRequest":      (4, 5),
    "ReturnLine":         (4, 6),
    "Inspection":         (4, 7),
    "StaffRole":          (4, 8),

    # Row 5: AI Advisory (near Customer left!), Payment Ancestor, AddressSnapshot, Fulfilment, ReturnRemedy Ancestor, Review
    "PolicyDocument":     (5, 0),
    "AdviceSession":      (5, 1),
    "Payment":            (5, 2),
    "AddressSnapshot":    (5, 3),
    "Shipment":           (5, 4),
    "Carrier":            (5, 5),
    "TrackingEvent":      (5, 6),
    "ReturnRemedy":       (5, 7),
    "LoyaltyTier":        (5, 8),

    # Row 6: AI Search/Feedback, Payment Subclasses (Cols 1..4), ReturnRemedy Subclasses (Cols 6..8)
    "SearchIndex":        (6, 0),
    "CardPayment":        (6, 1),
    "EWalletPayment":     (6, 2),
    "BankTransferPayment":(6, 3),
    "CashOnDelivery":     (6, 4),
    "Review":             (6, 5),
    "RefundRemedy":       (6, 6),
    "ExchangeRemedy":     (6, 7),
    "StoreCreditRemedy":  (6, 8),

    # Row 7: AIFeedback & RefundAllocation neatly positioned without blocking rows
    "AIFeedback":         (7, 0),
    "RefundAllocation":   (7, 6),
}

# Inheritance trees (parent -> [children], routed via crisp horizontal fork bus)
INHERITANCE_TREES = [
    ("Account",      ["Administrator", "StaffMember", "Customer"], "S"),
    ("Product",      ["ApparelGarment", "FootwearItem", "FashionAccessory"], "S"),
    ("Payment",      ["CardPayment", "EWalletPayment", "BankTransferPayment", "CashOnDelivery"], "S"),
    ("ReturnRemedy", ["RefundRemedy", "ExchangeRemedy", "StoreCreditRemedy"], "S"),
]

# All Semantic UML Relationships (Association, Composition, Aggregation, Reflexive, AssociationClass)
# Format: (key, kind, from, to, label, fromRole, toRole, fromMult, toMult, nav)
RELATIONSHIPS = [
    # Reflexive / Self-Association
    ("r_cat_self",   "Association", "Category",       "Category",           "parent of",    "parent",   "subcategories", "0..1", "0..*", "to"),

    # Aggregations (hollow diamond on 'from' = whole)
    ("r_cat_prod",   "Aggregation", "Category",       "Product",            "classifies",   "category", "products",      "1",    "0..*", "to"),
    ("r_col_prod",   "Aggregation", "Collection",     "Product",            "curates",      "collections","products",    "0..*", "1..*", "to"),
    ("r_look_var",   "Aggregation", "Lookbook",       "ProductVariant",     "styles",       "lookbooks","variants",      "0..*", "1..*", "to"),
    ("r_wish_var",   "Aggregation", "Wishlist",       "ProductVariant",     "saves",        "wishlist", "variants",      "0..*", "0..*", "to"),

    # Compositions (solid diamond on 'from' = strict owner)
    ("r_prod_var",   "Composition", "Product",        "ProductVariant",     "offers",       "product",  "variants",      "1",    "1..*", "to"),
    ("r_prod_med",   "Composition", "Product",        "ProductMedia",       "displays",     "product",  "media",         "1",    "1..*", "to"),
    ("r_sc_meas",    "Composition", "SizeChart",      "SizeMeasurement",    "defines",      "chart",    "rows",          "1",    "1..*", "to"),
    ("r_po_line",    "Composition", "PurchaseOrder",  "PurchaseOrderLine",  "contains",     "po",       "lines",         "1",    "1..*", "to"),
    ("r_loy_tx",     "Composition", "LoyaltyAccount", "LoyaltyTransaction", "records",      "account",  "entries",       "1",    "0..*", "to"),
    ("r_cart_line",  "Composition", "Cart",           "CartLine",           "contains",     "cart",     "lines",         "1",    "0..*", "to"),
    ("r_ord_line",   "Composition", "Order",          "OrderLine",          "contains",     "order",    "lines",         "1",    "1..*", "to"),
    ("r_ord_snap",   "Composition", "Order",          "AddressSnapshot",    "ships to",     "order",    "snapshot",      "1",    "1",    "to"),
    ("r_shp_evt",    "Composition", "Shipment",       "TrackingEvent",      "logs",         "shipment", "events",        "1",    "0..*", "to"),
    ("r_ret_line",   "Composition", "ReturnRequest",  "ReturnLine",         "includes",     "request",  "lines",         "1",    "1..*", "to"),
    ("r_rline_insp", "Composition", "ReturnLine",     "Inspection",         "verified by",  "line",     "inspections",   "1",    "0..*", "to"),
    ("r_ref_alloc",  "Composition", "RefundRemedy",   "RefundAllocation",   "distributes",  "refund",   "allocations",   "1",    "1..*", "to"),

    # Standard Associations (with multiplicities, role names & verbs)
    ("r_cust_body",  "Association", "Customer",       "BodyProfile",        "maintains",    "customer", "profile",       "1",    "0..1", "to"),
    ("r_cust_addr",  "Association", "Customer",       "Address",            "keeps",        "customer", "addresses",     "1",    "0..*", "to"),
    ("r_cust_wish",  "Association", "Customer",       "Wishlist",           "owns",         "customer", "wishlist",      "1",    "0..1", "to"),
    ("r_cust_loy",   "Association", "Customer",       "LoyaltyAccount",     "enrols in",    "customer", "loyalty",       "1",    "0..1", "to"),
    ("r_cust_cart",  "Association", "Customer",       "Cart",               "owns",         "customer", "cart",          "1",    "0..1", "to"),
    ("r_cust_ord",   "Association", "Customer",       "Order",              "places",       "customer", "orders",        "1",    "0..*", "to"),
    ("r_cust_noti",  "Association", "Customer",       "Notification",       "receives",     "customer", "notices",       "1",    "0..*", "to"),
    ("r_cust_tkt",   "Association", "Customer",       "SupportTicket",      "opens",        "customer", "tickets",       "1",    "0..*", "to"),
    ("r_cust_adv",   "Association", "Customer",       "AdviceSession",      "asks",         "customer", "sessions",      "0..1", "0..*", "to"),
    ("r_cust_fb",    "Association", "Customer",       "AIFeedback",         "rates",        "customer", "feedback",      "0..1", "0..*", "to"),
    ("r_staff_tkt",  "Association", "StaffMember",    "SupportTicket",      "handles",      "agent",    "tickets",       "0..1", "0..*", "to"),
    ("r_staff_mov",  "Association", "StaffMember",    "StockMovement",      "authorizes",   "staff",    "movements",     "0..1", "0..*", "to"),
    ("r_prod_sc",    "Association", "Product",        "SizeChart",          "uses",         "products", "sizeChart",     "0..*", "0..1", "to"),
    ("r_sup_po",     "Association", "Supplier",       "PurchaseOrder",      "fulfils",      "supplier", "orders",        "1",    "0..*", "to"),
    ("r_po_wh",      "Association", "PurchaseOrder",  "Warehouse",          "delivers to",  "po",       "warehouse",     "0..*", "1",    "to"),
    ("r_pol_var",    "Association", "PurchaseOrderLine","ProductVariant",   "orders",       "poLines",  "variant",       "0..*", "1",    "to"),
    ("r_cl_var",     "Association", "CartLine",       "ProductVariant",     "selects",      "cartLines","variant",       "0..*", "1",    "to"),
    ("r_ol_var",     "Association", "OrderLine",      "ProductVariant",     "purchases",    "orderLines","variant",      "0..*", "1",    "to"),
    ("r_ord_vouch",  "Association", "Order",          "Voucher",            "applies",      "orders",   "voucher",       "0..*", "0..1", "to"),
    ("r_ord_res",    "Association", "Order",          "StockReservation",   "reserves",     "order",    "holds",         "1",    "0..*", "to"),
    ("r_res_var",    "Association", "StockReservation","ProductVariant",    "locks",        "holds",    "variant",       "0..*", "1",    "to"),
    ("r_mov_var",    "Association", "StockMovement",  "ProductVariant",     "adjusts",      "movements","variant",       "0..*", "1",    "to"),
    ("r_ord_pay",    "Association", "Order",          "Payment",            "paid by",      "order",    "payments",      "1",    "0..*", "to"),
    ("r_ord_shp",    "Association", "Order",          "Shipment",           "shipped via",  "order",    "shipments",     "1",    "0..*", "to"),
    ("r_shp_car",    "Association", "Shipment",       "Carrier",            "carried by",   "shipments","carrier",       "0..*", "1",    "to"),
    ("r_ord_ret",    "Association", "Order",          "ReturnRequest",      "initiates",    "order",    "returns",       "1",    "0..*", "to"),
    ("r_rl_ol",      "Association", "ReturnLine",     "OrderLine",          "returns",      "retLines", "orderLine",     "0..*", "1",    "to"),
    ("r_ret_rem",    "Association", "ReturnRequest",  "ReturnRemedy",       "resolves via", "request",  "remedies",      "1",    "0..*", "to"),
    ("r_pay_ref",    "Association", "Payment",        "RefundRemedy",       "refunded by",  "payment",  "refunds",       "1",    "0..*", "to"),
    ("r_ol_alloc",   "Association", "OrderLine",      "RefundAllocation",   "entitles",     "orderLine","allocations",   "1",    "0..*", "to"),
    ("r_ex_var",     "Association", "ExchangeRemedy", "ProductVariant",     "replaces with","exchanges","replacement",   "0..*", "1",    "to"),
    ("r_ol_rev",     "Association", "OrderLine",      "Review",             "reviewed by",  "orderLine","review",        "1",    "0..1", "to"),
    ("r_pol_adv",    "Association", "PolicyDocument", "AdviceSession",      "grounds",      "policies", "sessions",      "0..*", "0..*", "to"),
    ("r_idx_fb",     "Association", "SearchIndex",    "AIFeedback",         "evaluated by", "index",    "feedback",      "0..1", "0..*", "to"),

    # Base M:N Associations that host Association Classes!
    ("r_var_wh",     "Association", "ProductVariant", "Warehouse",          "stocked at",   "variants", "warehouses",    "0..*", "1..*", "none"),
    ("r_cust_vouch", "Association", "Customer",       "Voucher",            "redeems",      "customers","vouchers",      "0..*", "0..*", "none"),
]

# Association Classes attached via dashed line to their base association
ASSOC_CLASSES = [
    ("ac_inv",   "r_var_wh",     "InventoryBalance"),
    ("ac_vred",  "r_cust_vouch", "VoucherRedemption"),
]


def build_rows(
    boxes: Dict[str, vp.Box],
    routed_rels: Dict[str, List[Tuple[int, int]]],
    assoc_cls_pts: Dict[str, List[Tuple[int, int]]],
    measure_only: bool = False,
) -> List[List[object]]:
    save_path = "" if measure_only else str(vp.V6_VPP)
    rows: List[List[object]] = [
        ["BUILD_CLASS", EXPORT_BASE, DIAGRAM_TITLE, MODEL_PKG, save_path, "1" if measure_only else "0", "0"]
    ]
    cls_map = {c["key"]: c for c in spec.DOMAIN_CLASSES}
    for key in GRID_POS:
        b = boxes[key]
        if key in spec.ENUMS:
            rows.append(["CLS", key, key, b.x, b.y, b.w, b.h, "", "0", "enumeration", ZONE_COLORS["enum"], "0"])
            for lit in spec.ENUMS[key]:
                rows.append(["ENUM", key, lit])
        else:
            c = cls_map[key]
            color = ZONE_COLORS.get(c["zone"], "#AEDCF2")
            rows.append(["CLS", key, c["name"], b.x, b.y, b.w, b.h, "", "1" if c["abstract"] else "0", "", color, "0"])
            for vis, aname in c["analysis_attrs"]:
                rows.append(["ATTR", key, vis, aname, "", "", "0", "0"])
            for vis, oname in c["analysis_ops"]:
                rows.append(["OP", key, vis, oname, "", "", "0", "0"])

    if not measure_only:
        # Inheritance trees
        for pkey, children, _ in INHERITANCE_TREES:
            for ck in children:
                rk = f"gen_{pkey}_{ck}"
                pts = vp.format_points(routed_rels[rk])
                rows.append(["REL", rk, "Generalization", pkey, ck, "", "", "", "", "", "", "", pts])

        # Semantic relationships (in Analysis Class Diagram, show crisp multiplicity + verb label;
        # show role names only on reflexive Category so hubs never stack repetitive role labels!)
        for r in RELATIONSHIPS:
            rk, kind, fk, tk, label, fr, tr, fm, tm, nav = r
            show_fr = fr if rk == "r_cat_self" else ""
            show_tr = tr if rk == "r_cat_self" else ""
            pts = vp.format_points(routed_rels[rk])
            rows.append(["REL", rk, kind, fk, tk, label, show_fr, show_tr, fm, tm, nav, "", pts])

        # Association classes
        for ack, base_rk, cls_key in ASSOC_CLASSES:
            pts = vp.format_points(assoc_cls_pts.get(ack, []))
            rows.append(["REL", ack, "AssociationClass", base_rk, cls_key, "", "", "", "", "", "", "", pts])

    return rows


def compute_grid_boxes(measured: Dict[str, Tuple[int, int]], col_gap: int = 165, row_gap: int = 125) -> Tuple[Dict[str, vp.Box], List[int], List[int]]:
    max_r = max(r for r, _ in GRID_POS.values()) + 1
    max_c = max(c for _, c in GRID_POS.values()) + 1
    col_w = [180] * max_c
    row_h = [90] * max_r
    padded: Dict[str, Tuple[int, int]] = {}
    for k, (r, c) in GRID_POS.items():
        mw, mh = measured.get(k, (200, 130))
        w = max(175, mw + 24)
        h = max(85, mh + 16)
        padded[k] = (w, h)
        col_w[c] = max(col_w[c], w)
        row_h[r] = max(row_h[r], h)

    margin_x, margin_y = 120, 100
    col_x = [margin_x]
    for c in range(max_c - 1):
        col_x.append(col_x[-1] + col_w[c] + col_gap)
    row_y = [margin_y]
    for r in range(max_r - 1):
        row_y.append(row_y[-1] + row_h[r] + row_gap)

    boxes: Dict[str, vp.Box] = {}
    for k, (r, c) in GRID_POS.items():
        w, h = padded[k]
        # Center horizontally in column, vertically centered in row
        x = col_x[c] + (col_w[c] - w) // 2
        y = row_y[r] + (row_h[r] - h) // 2
        boxes[k] = vp.Box(k, x, y, w, h)

    # Compute orthogonal gutter midlines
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
    # Verify all GRID_POS keys are unique cell coordinates
    seen_cells = {}
    for k, rc in GRID_POS.items():
        if rc in seen_cells:
            raise ValueError(f"Duplicate grid cell {rc}: {seen_cells[rc]} and {k}")
        seen_cells[rc] = k

    # Pass 1: Measure exact native VP dimensions
    dummy_boxes = {k: vp.Box(k, 50 + (i % 9) * 260, 50 + (i // 9) * 220, 220, 140) for i, k in enumerate(GRID_POS)}
    print("Pass 1: Native VP size measurement...", flush=True)
    res1 = vp.send_vp_job(build_rows(dummy_boxes, {}, {}, measure_only=True))
    print(" ", res1, flush=True)
    measured = vp.read_measured(EXPORT_BASE)
    print(f"  Measured {len(measured)} classifiers.", flush=True)

    # Pass 2: Compute spacious grid layout + orthogonal routing
    boxes, x_ch, y_ch = compute_grid_boxes(measured, col_gap=170, row_gap=125)
    router = vp.OrthogonalRouter(boxes, x_ch, y_ch, box_pad=12, stub_len=24)

    routed: Dict[str, List[Tuple[int, int]]] = {}
    audit_map: Dict[str, Tuple[str, str, List[Tuple[int, int]]]] = {}

    # 1. Route clean UML inheritance fork buses first
    for pkey, children, side in INHERITANCE_TREES:
        bus = router.route_tree_bus(pkey, children, parent_side=side)
        for ck, pts in bus.items():
            rk = f"gen_{pkey}_{ck}"
            routed[rk] = pts
            audit_map[rk] = (pkey, ck, pts)

    # 2. Prepare edge dicts & spread attachment ports
    edge_dicts = []
    for r in RELATIONSHIPS:
        rk, kind, fk, tk = r[0], r[1], r[2], r[3]
        e = {"key": rk, "from": fk, "to": tk}
        # Route the two base M:N associations cleanly next to their AssociationClass!
        if rk == "r_var_wh":
            e["from_side"], e["to_side"] = "N", "W"
        elif rk == "r_cust_vouch":
            e["from_side"], e["to_side"] = "S", "E"
        elif rk == "r_cust_tkt":
            e["from_side"], e["to_side"] = "W", "N"
        elif rk == "r_cust_noti":
            e["from_side"], e["to_side"] = "W", "N"
        elif rk == "r_cust_adv":
            e["from_side"], e["to_side"] = "W", "W"
        elif rk == "r_cust_fb":
            e["from_side"], e["to_side"] = "W", "W"
        elif rk == "r_cust_wish":
            e["from_side"], e["to_side"] = "E", "N"
        edge_dicts.append(e)

    vp.assign_spread_ratios(edge_dicts, boxes)

    # Route shorter edges first so local relationships stay ultra-clean and straight
    edge_dicts.sort(key=lambda e: abs(boxes[e["from"]].cx - boxes[e["to"]].cx) + abs(boxes[e["from"]].cy - boxes[e["to"]].cy))

    for e in edge_dicts:
        rk, fk, tk = e["key"], e["from"], e["to"]
        if fk == tk:
            pts = router.route_self_loop(fk)
        else:
            pts = router.route_edge(fk, tk, e["from_side"], e["to_side"], e["from_ratio"], e["to_ratio"])
        routed[rk] = pts
        audit_map[rk] = (fk, tk, pts)

    # 3. Route AssociationClass dashed stems cleanly to the nearest point on the base association!
    assoc_cls_pts: Dict[str, List[Tuple[int, int]]] = {}
    for ack, base_rk, cls_key in ASSOC_CLASSES:
        base_pts = routed[base_rk]
        cb = boxes[cls_key]
        # Pick the segment midpoint closest to the AssociationClass center!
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

    # Pass 3: Render & Export in Visual Paradigm
    print("Pass 2: Rendering & exporting in Visual Paradigm...", flush=True)
    res2 = vp.send_vp_job(build_rows(boxes, routed, assoc_cls_pts, measure_only=False))
    print(" ", res2, flush=True)


if __name__ == "__main__":
    main()
