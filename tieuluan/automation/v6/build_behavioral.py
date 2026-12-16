"""
Build all 12 Behavioral & System Architecture Diagrams natively in Visual Paradigm
(VP default colors, crisp orthogonal routing, zero overlaps) for BOTH:
  - D:/PROJECTS/ISA-D/tieuluan/v6/diagrams/AtelierFashion_V6.vpp
  - D:/PROJECTS/ISA-D/tieuluan/v6-core/diagrams/AtelierFashion_V6_Core.vpp
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import List, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vp_engine as vp


def pts_str(pts: List[Tuple[int, int]]) -> str:
    return vp.format_points(vp.simplify_orthogonal(pts))


def d05_context(prefix: str, save_vpp: str) -> List[List[object]]:
    rows: List[List[object]] = [
        ["BUILD_UML", "05-context-diagram", "COMPONENT_DIAGRAM", f"{prefix} | 05 - System Context Diagram", f"{prefix}_05_Context", save_vpp],
        # Center system
        ["NODE", "sys", "Component", "Atelier Fashion Ecommerce\nInformation System", 560, 260, 320, 150, "", "system"],
        # External entities around perimeter (wide horizontal clearance for crisp labels)
        ["NODE", "ext_cust", "Component", "Visitor & Customer\n(Web / Mobile Browser)", 30, 60, 265, 95, "", "external"],
        ["NODE", "ext_staff", "Component", "Internal Staff\n(Merch / Warehouse / CS / Finance / Admin)", 30, 290, 285, 95, "", "external"],
        ["NODE", "ext_sup", "Component", "Garment Supplier\n(Off-system Procurement)", 30, 510, 265, 95, "", "external"],
        ["NODE", "ext_pay", "Component", "Payment Provider\n(Stripe / VNPay / MoMo)", 1125, 60, 265, 95, "", "external"],
        ["NODE", "ext_ship", "Component", "Shipping Carrier\n(GHN / Express Logistics)", 1125, 290, 265, 95, "", "external"],
        ["NODE", "ext_ai", "Component", "Multimodal AI Services\n(CLIP / PhoWhisper / LLM)", 1125, 510, 265, 95, "", "external"],
        # Clean orthogonal labeled flows
        ["EDGE", "e1", "Association", "ext_cust", "sys", "Search, cart, quote consent,\norders & returns", "", "", pts_str([(295, 108), (650, 108), (650, 260)])],
        ["EDGE", "e2", "Association", "ext_staff", "sys", "Catalogue, stock, packing,\ninspections & reports", "", "", pts_str([(315, 337), (560, 337)])],
        ["EDGE", "e3", "Association", "ext_sup", "sys", "Purchase orders &\nstock receipt notes", "", "", pts_str([(295, 557), (650, 557), (650, 410)])],
        ["EDGE", "e4", "Association", "sys", "ext_pay", "Hosted payment/refund &\nsigned webhooks", "", "", pts_str([(790, 260), (790, 108), (1125, 108)])],
        ["EDGE", "e5", "Association", "sys", "ext_ship", "Waybill dispatch &\nsigned tracking events", "", "", pts_str([(880, 337), (1125, 337)])],
        ["EDGE", "e6", "Association", "sys", "ext_ai", "Embeddings, voice transcription\n& grounded RAG", "", "", pts_str([(790, 410), (790, 557), (1125, 557)])],
    ]
    return rows


def d06_use_case_general(prefix: str, save_vpp: str) -> List[List[object]]:
    rows: List[List[object]] = [
        ["BUILD_UML", "06-use-case-general", "USE_CASE_DIAGRAM", f"{prefix} | 06 - General Use Case Diagram", f"{prefix}_06_UC_General", save_vpp],
        ["NODE", "sys", "System", "Atelier Fashion Ecommerce System", 270, 30, 730, 880, "", ""],
        # Left Actors (Shopper + Customer Service aligned cleanly with left-column UCs)
        ["NODE", "a_vis", "Actor", "Visitor", 55, 85, 90, 80, "", ""],
        ["NODE", "a_cust", "Actor", "Customer", 55, 340, 90, 80, "", ""],
        ["NODE", "a_cs", "Actor", "Customer Service", 55, 620, 90, 80, "", ""],
        # Right Actors (External providers + Ops/Finance/Admin aligned right next to right-column UCs!)
        ["NODE", "a_pay", "Actor", "Payment Provider", 1120, 110, 90, 80, "", ""],
        ["NODE", "a_merch", "Actor", "Merchandiser", 1120, 240, 90, 80, "", ""],
        ["NODE", "a_wh", "Actor", "Warehouse Staff", 1120, 380, 90, 80, "", ""],
        ["NODE", "a_ship", "Actor", "Shipping Provider", 1120, 505, 90, 80, "", ""],
        ["NODE", "a_fin", "Actor", "Finance Staff", 1120, 625, 90, 80, "", ""],
        ["NODE", "a_mgr", "Actor", "Manager", 1120, 735, 90, 80, "", ""],
        ["NODE", "a_adm", "Actor", "Administrator", 1120, 835, 90, 80, "", ""],
        # Actor generalization: Customer inherits from Visitor (VP Generalization: from=super, to=sub)
        ["EDGE", "g_vc", "Generalization", "a_vis", "a_cust", "", "", "", pts_str([(100, 165), (100, 340)])],
        # Left column UCs (Shopper & AI)
        ["NODE", "uc01", "UseCase", "UC01 Browse Fashion Catalogue", 310, 70, 290, 52, "sys", ""],
        ["NODE", "uc19", "UseCase", "UC19-20 AI Search & Recommendations", 310, 145, 290, 52, "sys", ""],
        ["NODE", "uc02", "UseCase", "UC02 Manage Account & Addresses", 310, 225, 290, 52, "sys", ""],
        ["NODE", "uc03", "UseCase", "UC03 Manage Variant Cart & Voucher", 310, 300, 290, 52, "sys", ""],
        ["NODE", "uc04", "UseCase", "UC04 Place Order & Checkout", 310, 375, 290, 52, "sys", ""],
        ["NODE", "uc06", "UseCase", "UC06-07 Track & Cancel Order", 310, 450, 290, 52, "sys", ""],
        ["NODE", "uc08", "UseCase", "UC08 Request Return or Exchange", 310, 540, 290, 52, "sys", ""],
        ["NODE", "uc18", "UseCase", "UC17-18 Reviews, Notices & AI Advice", 310, 635, 290, 52, "sys", ""],
        # Right column UCs (Operations, Finance & Admin)
        ["NODE", "uc05", "UseCase", "UC05 Reconcile Payment Events", 670, 125, 290, 52, "sys", ""],
        ["NODE", "uc09", "UseCase", "UC09 Maintain Catalogue & Size Charts", 670, 255, 290, 52, "sys", ""],
        ["NODE", "uc10", "UseCase", "UC10 Receive & Adjust Warehouse Stock", 670, 365, 290, 52, "sys", ""],
        ["NODE", "uc11", "UseCase", "UC11-12 Fulfil Order & Carrier Events", 670, 470, 290, 52, "sys", ""],
        ["NODE", "uc13", "UseCase", "UC13 Inspect Return & Allocate Exchange", 670, 575, 290, 52, "sys", ""],
        ["NODE", "uc14", "UseCase", "UC14 Process Refunds & Reconciliation", 670, 675, 290, 52, "sys", ""],
        ["NODE", "uc15", "UseCase", "UC15 View Management Reports", 670, 760, 290, 52, "sys", ""],
        ["NODE", "uc16", "UseCase", "UC16 Administer Staff Access & Audit", 670, 845, 290, 52, "sys", ""],
        # Left actor associations (clean vertical bus on x=190..235)
        ["EDGE", "u1", "Association", "a_vis", "uc01", "", "", "", pts_str([(145, 115), (210, 115), (210, 96), (310, 96)])],
        ["EDGE", "u2", "Association", "a_vis", "uc19", "", "", "", pts_str([(145, 135), (210, 135), (210, 171), (310, 171)])],
        ["EDGE", "u3", "Association", "a_cust", "uc02", "", "", "", pts_str([(145, 360), (200, 360), (200, 251), (310, 251)])],
        ["EDGE", "u4", "Association", "a_cust", "uc03", "", "", "", pts_str([(145, 370), (215, 370), (215, 326), (310, 326)])],
        ["EDGE", "u5", "Association", "a_cust", "uc04", "", "", "", pts_str([(145, 380), (230, 380), (230, 401), (310, 401)])],
        ["EDGE", "u6", "Association", "a_cust", "uc06", "", "", "", pts_str([(145, 390), (230, 390), (230, 476), (310, 476)])],
        ["EDGE", "u7", "Association", "a_cust", "uc08", "", "", "", pts_str([(145, 400), (215, 400), (215, 558), (310, 558)])],
        ["EDGE", "u8", "Association", "a_cust", "uc18", "", "", "", pts_str([(145, 410), (195, 410), (195, 650), (310, 650)])],
        ["EDGE", "u13", "Association", "a_cs", "uc08", "", "", "", pts_str([(145, 645), (235, 645), (235, 574), (310, 574)])],
        ["EDGE", "u14", "Association", "a_cs", "uc18", "", "", "", pts_str([(145, 665), (310, 665)])],
        ["EDGE", "u14b", "Association", "a_cs", "uc13", "", "", "", pts_str([(145, 685), (235, 685), (235, 725), (630, 725), (630, 601), (670, 601)])],
        # Right actor associations (short, zero cross-system lines!)
        ["EDGE", "u15", "Association", "a_pay", "uc05", "", "", "", pts_str([(1120, 145), (960, 145)])],
        ["EDGE", "u16", "Association", "a_pay", "uc14", "", "", "", pts_str([(1120, 165), (1085, 165), (1085, 695), (960, 695)])],
        ["EDGE", "u9", "Association", "a_merch", "uc09", "", "", "", pts_str([(1120, 280), (960, 280)])],
        ["EDGE", "u10", "Association", "a_wh", "uc10", "", "", "", pts_str([(1120, 405), (1030, 405), (1030, 391), (960, 391)])],
        ["EDGE", "u11", "Association", "a_wh", "uc11", "", "", "", pts_str([(1120, 420), (1045, 420), (1045, 488), (960, 488)])],
        ["EDGE", "u12", "Association", "a_wh", "uc13", "", "", "", pts_str([(1120, 435), (1060, 435), (1060, 601), (960, 601)])],
        ["EDGE", "u17", "Association", "a_ship", "uc11", "", "", "", pts_str([(1120, 540), (1025, 540), (1025, 504), (960, 504)])],
        ["EDGE", "u18", "Association", "a_fin", "uc05", "", "", "", pts_str([(1120, 645), (1072, 645), (1072, 160), (960, 160)])],
        ["EDGE", "u19", "Association", "a_fin", "uc14", "", "", "", pts_str([(1120, 665), (1035, 665), (1035, 708), (960, 708)])],
        ["EDGE", "u20", "Association", "a_fin", "uc15", "", "", "", pts_str([(1120, 680), (1020, 680), (1020, 778), (960, 778)])],
        ["EDGE", "u21", "Association", "a_mgr", "uc15", "", "", "", pts_str([(1120, 785), (960, 785)])],
        ["EDGE", "u22", "Association", "a_adm", "uc16", "", "", "", pts_str([(1120, 871), (960, 871)])],
        # Key include relationship
        ["EDGE", "inc1", "Include", "uc04", "uc05", "", "", "", pts_str([(600, 401), (635, 401), (635, 151), (670, 151)])],
    ]
    return rows


def d07_use_case_customer_ai(prefix: str, save_vpp: str) -> List[List[object]]:
    rows: List[List[object]] = [
        ["BUILD_UML", "07-use-case-customer-ai", "USE_CASE_DIAGRAM", f"{prefix} | 07 - Detailed Use Case: Shopping & AI Discovery", f"{prefix}_07_UC_Detail", save_vpp],
        ["NODE", "sys", "System", "Atelier Fashion — Customer Shopping & AI Discovery", 230, 30, 770, 670, "", ""],
        ["NODE", "a_vis", "Actor", "Visitor", 50, 120, 90, 80, "", ""],
        ["NODE", "a_cust", "Actor", "Customer", 50, 390, 90, 80, "", ""],
        ["NODE", "a_pay", "Actor", "Payment Provider", 1070, 470, 90, 80, "", ""],
        ["EDGE", "g1", "Generalization", "a_vis", "a_cust", "", "", "", pts_str([(95, 200), (95, 390)])],
        # Primary UCs
        ["NODE", "uc19", "UseCase", "UC19 Multimodal AI Search", 280, 90, 260, 64, "sys", ""],
        ["NODE", "uc20", "UseCase", "UC20 Compare Alternatives", 280, 195, 260, 54, "sys", ""],
        ["NODE", "uc03", "UseCase", "UC03 Manage Variant Cart", 280, 295, 260, 54, "sys", ""],
        ["NODE", "uc04", "UseCase", "UC04 Place Order", 280, 405, 260, 64, "sys", ""],
        ["NODE", "uc21", "UseCase", "UC21 Ask Policy Advice (RAG)", 280, 575, 260, 64, "sys", ""],
        # Included / Extended UCs
        ["NODE", "uc_voice", "UseCase", "Search by Voice (PhoWhisper)", 675, 65, 275, 50, "sys", ""],
        ["NODE", "uc_img", "UseCase", "Search by Image (CLIP)", 675, 140, 275, 50, "sys", ""],
        ["NODE", "uc_vouch", "UseCase", "Apply Promotional Voucher", 675, 255, 275, 50, "sys", ""],
        ["NODE", "uc_quote", "UseCase", "Validate Quote & Consent", 675, 335, 275, 50, "sys", ""],
        ["NODE", "uc_res", "UseCase", "Reserve SKU Stock Atomically", 675, 415, 275, 50, "sys", ""],
        ["NODE", "uc_pay", "UseCase", "Initiate Hosted Payment", 675, 495, 275, 50, "sys", ""],
        ["NODE", "uc_hand", "UseCase", "Handoff to Support Agent", 675, 582, 275, 50, "sys", ""],
        # Actor associations
        ["EDGE", "a1", "Association", "a_vis", "uc19", "", "", "", pts_str([(140, 148), (200, 148), (200, 122), (280, 122)])],
        ["EDGE", "a2", "Association", "a_vis", "uc20", "", "", "", pts_str([(140, 168), (200, 168), (200, 222), (280, 222)])],
        ["EDGE", "a3", "Association", "a_cust", "uc03", "", "", "", pts_str([(140, 412), (200, 412), (200, 322), (280, 322)])],
        ["EDGE", "a4", "Association", "a_cust", "uc04", "", "", "", pts_str([(140, 432), (280, 432)])],
        ["EDGE", "a5", "Association", "a_cust", "uc21", "", "", "", pts_str([(140, 452), (200, 452), (200, 607), (280, 607)])],
        ["EDGE", "a6", "Association", "a_pay", "uc_pay", "", "", "", pts_str([(1070, 520), (950, 520)])],
        # VP OpenAPI IExtend: from=base (arrow target & extension points), to=extending (tail) -> UML 2.5 extension --<<Extend>>--> base!
        ["EDGE", "ex1", "Extend", "uc19", "uc_voice", "", "", "", pts_str([(540, 110), (610, 110), (610, 90), (675, 90)])],
        ["EDGE", "ex2", "Extend", "uc19", "uc_img", "", "", "", pts_str([(540, 134), (610, 134), (610, 165), (675, 165)])],
        ["EDGE", "ex3", "Extend", "uc04", "uc_vouch", "", "", "", pts_str([(540, 418), (590, 418), (590, 280), (675, 280)])],
        # VP OpenAPI IInclude: from=base, to=included -> UML 2.5 base --<<Include>>--> included!
        ["EDGE", "in1", "Include", "uc04", "uc_quote", "", "", "", pts_str([(540, 430), (612, 430), (612, 360), (675, 360)])],
        ["EDGE", "in2", "Include", "uc04", "uc_res", "", "", "", pts_str([(540, 442), (675, 442)])],
        ["EDGE", "in3", "Include", "uc04", "uc_pay", "", "", "", pts_str([(540, 454), (612, 454), (612, 520), (675, 520)])],
        ["EDGE", "ex4", "Extend", "uc21", "uc_hand", "", "", "", pts_str([(540, 607), (675, 607)])],
    ]
    return rows


def d08_activity_checkout(prefix: str, save_vpp: str) -> List[List[object]]:
    rows: List[List[object]] = [
        ["BUILD_UML", "08-activity-checkout", "ACTIVITY_DIAGRAM", f"{prefix} | 08 - Activity: Checkout & Atomic Stock Reservation", f"{prefix}_08_Act_Checkout", save_vpp],
        ["SWIMLANE", 30, 20, 1120, 920],
        ["LANE", "l_cust", "Customer", 30, 20, 330, 920],
        ["LANE", "l_sys", "Atelier System (Service & DB)", 360, 20, 460, 920],
        ["LANE", "l_pay", "Payment Provider", 820, 20, 330, 920],
        # Customer lane
        ["NODE", "s0", "InitialNode", "", 180, 75, 24, 24, "l_cust", ""],
        ["NODE", "a1", "ActivityAction", "Select address, voucher\n& request checkout quote", 80, 130, 225, 56, "l_cust", ""],
        ["NODE", "a3", "ActivityAction", "Review server quote\n& confirm payment consent", 80, 245, 225, 56, "l_cust", ""],
        ["NODE", "a8", "ActivityAction", "Complete hosted payment\n(Card / E-Wallet / COD)", 80, 635, 225, 56, "l_cust", ""],
        ["NODE", "a11", "ActivityAction", "View Confirmed Order\nor Rejection Notice", 80, 795, 225, 54, "l_cust", ""],
        ["NODE", "f0", "ActivityFinalNode", "", 180, 880, 26, 26, "l_cust", ""],
        # System lane (generous vertical clearance below diamonds so guards never touch boxes)
        ["NODE", "a2", "ActivityAction", "Compute quote hash, shipping\n& validate voucher eligibility", 460, 130, 260, 56, "l_sys", ""],
        ["NODE", "d1", "DecisionNode", "", 570, 255, 40, 40, "l_sys", ""],
        ["NODE", "a4", "ActivityAction", "Lock inventory rows in sorted SKU\norder & check available >= qty", 460, 365, 260, 56, "l_sys", ""],
        ["NODE", "d2", "DecisionNode", "", 570, 455, 40, 40, "l_sys", ""],
        ["NODE", "a5", "ActivityAction", "Commit Order, OrderLines,\n15m Reservations & Outbox", 460, 565, 260, 56, "l_sys", ""],
        ["NODE", "a6", "ActivityAction", "Rollback transaction &\nreturn 409 Conflict", 460, 725, 260, 52, "l_sys", ""],
        ["NODE", "a10", "ActivityAction", "Verify webhook signature,\nsave InboxEvent & markPaid()", 460, 805, 260, 56, "l_sys", ""],
        # Payment Provider lane
        ["NODE", "a7", "ActivityAction", "Create hosted payment\nsession (idempotent key)", 865, 565, 240, 56, "l_pay", ""],
        ["NODE", "a9", "ActivityAction", "Capture funds & emit\nsigned webhook event", 865, 700, 240, 56, "l_pay", ""],
        # Control flows (VP automatically wraps guards in [...], so pass plain guard text!)
        ["EDGE", "cf1", "ControlFlow", "s0", "a1", "", "", "", ""],
        ["EDGE", "cf2", "ControlFlow", "a1", "a2", "", "", "", pts_str([(305, 158), (460, 158)])],
        ["EDGE", "cf3", "ControlFlow", "a2", "a3", "", "", "", pts_str([(590, 186), (590, 218), (192, 218), (192, 245)])],
        ["EDGE", "cf4", "ControlFlow", "a3", "d1", "", "Submit quoteHash, key", "", pts_str([(305, 275), (570, 275)])],
        ["EDGE", "cf5", "ControlFlow", "d1", "a4", "", "quote valid", "", pts_str([(590, 295), (590, 365)])],
        ["EDGE", "cf6", "ControlFlow", "d1", "a6", "", "stale quote", "", pts_str([(610, 275), (775, 275), (775, 751), (720, 751)])],
        ["EDGE", "cf7", "ControlFlow", "a4", "d2", "", "", "", ""],
        ["EDGE", "cf8", "ControlFlow", "d2", "a5", "", "all SKUs available", "", pts_str([(590, 495), (590, 565)])],
        ["EDGE", "cf9", "ControlFlow", "d2", "a6", "", "short stock", "", pts_str([(570, 475), (410, 475), (410, 751), (460, 751)])],
        ["EDGE", "cf10", "ControlFlow", "a5", "a7", "", "", "", pts_str([(720, 593), (865, 593)])],
        ["EDGE", "cf11", "ControlFlow", "a7", "a8", "", "hostedUrl", "", pts_str([(985, 621), (985, 663), (305, 663)])],
        ["EDGE", "cf12", "ControlFlow", "a8", "a9", "", "", "", pts_str([(192, 691), (192, 718), (865, 718)])],
        ["EDGE", "cf13", "ControlFlow", "a9", "a10", "", "", "", pts_str([(985, 756), (985, 833), (720, 833)])],
        ["EDGE", "cf14", "ControlFlow", "a10", "a11", "", "", "", pts_str([(460, 833), (305, 833)])],
        ["EDGE", "cf15", "ControlFlow", "a6", "a11", "", "", "", pts_str([(460, 760), (345, 760), (345, 815), (305, 815)])],
        ["EDGE", "cf16", "ControlFlow", "a11", "f0", "", "", "", ""],
    ]
    return rows


def d09_activity_return(prefix: str, save_vpp: str) -> List[List[object]]:
    rows: List[List[object]] = [
        ["BUILD_UML", "09-activity-return-remedy", "ACTIVITY_DIAGRAM", f"{prefix} | 09 - Activity: Return Inspection, Exchange & Refund", f"{prefix}_09_Act_Return", save_vpp],
        ["SWIMLANE", 25, 20, 1200, 790],
        ["LANE", "l_cust", "Customer", 25, 20, 270, 790],
        ["LANE", "l_cs", "Customer Service", 295, 20, 290, 790],
        ["LANE", "l_wh", "Warehouse Staff", 585, 20, 320, 790],
        ["LANE", "l_fin", "Finance Staff", 905, 20, 320, 790],
        # Customer
        ["NODE", "s0", "InitialNode", "", 148, 75, 24, 24, "l_cust", ""],
        ["NODE", "c1", "ActivityAction", "Submit ReturnRequest\n(within 14d of delivery)", 60, 130, 200, 56, "l_cust", ""],
        ["NODE", "c2", "ActivityAction", "Ship returned garment\nto Atelier warehouse", 60, 330, 200, 56, "l_cust", ""],
        ["NODE", "c3", "ActivityAction", "Receive refund, exchange\nor rejection notice", 60, 630, 200, 56, "l_cust", ""],
        ["NODE", "f0", "ActivityFinalNode", "", 148, 735, 26, 26, "l_cust", ""],
        # CS
        ["NODE", "cs1", "ActivityAction", "Review eligibility &\nunit ordinal entitlement", 335, 130, 210, 56, "l_cs", ""],
        ["NODE", "d1", "DecisionNode", "", 420, 230, 40, 40, "l_cs", ""],
        ["NODE", "cs2", "ActivityAction", "Reject ReturnRequest &\nrelease ordinal claim", 335, 630, 210, 56, "l_cs", ""],
        # Warehouse
        ["NODE", "w1", "ActivityAction", "Receive parcel & record\nInspection (received/saleable)", 625, 330, 240, 58, "l_wh", ""],
        ["NODE", "w2", "ActivityAction", "Restore saleable units to\nonHand; log damaged qty", 625, 425, 240, 56, "l_wh", ""],
        ["NODE", "d2", "DecisionNode", "", 725, 515, 40, 40, "l_wh", ""],
        ["NODE", "w3", "ActivityAction", "Reserve equal-price SKU &\ndispatch ExchangeRemedy", 625, 630, 240, 58, "l_wh", ""],
        # Finance
        ["NODE", "fn1", "ActivityAction", "Compute unit-ordinal\nRefundAllocation (BR12)", 945, 505, 240, 58, "l_fin", ""],
        ["NODE", "fn2", "ActivityAction", "Commit RefundRemedy &\nenqueue provider Outbox", 945, 630, 240, 58, "l_fin", ""],
        # Flows
        ["EDGE", "r1", "ControlFlow", "s0", "c1", "", "", "", ""],
        ["EDGE", "r2", "ControlFlow", "c1", "cs1", "", "", "", pts_str([(260, 158), (335, 158)])],
        ["EDGE", "r3", "ControlFlow", "cs1", "d1", "", "", "", ""],
        ["EDGE", "r4", "ControlFlow", "d1", "c2", "", "approved", "", pts_str([(420, 250), (160, 250), (160, 330)])],
        ["EDGE", "r5", "ControlFlow", "d1", "cs2", "", "rejected", "", pts_str([(440, 270), (440, 630)])],
        ["EDGE", "r6", "ControlFlow", "c2", "w1", "", "", "", pts_str([(260, 358), (625, 358)])],
        ["EDGE", "r7", "ControlFlow", "w1", "w2", "", "", "", ""],
        ["EDGE", "r8", "ControlFlow", "w2", "d2", "", "", "", ""],
        ["EDGE", "r9", "ControlFlow", "d2", "w3", "", "exchange", "", pts_str([(745, 555), (745, 630)])],
        ["EDGE", "r10", "ControlFlow", "d2", "fn1", "", "refund", "", pts_str([(765, 535), (945, 535)])],
        ["EDGE", "r11", "ControlFlow", "fn1", "fn2", "", "", "", ""],
        ["EDGE", "r12", "ControlFlow", "cs2", "c3", "", "", "", pts_str([(335, 658), (260, 658)])],
        ["EDGE", "r13", "ControlFlow", "w3", "c3", "", "", "", pts_str([(745, 688), (745, 715), (210, 715), (210, 686)])],
        ["EDGE", "r14", "ControlFlow", "fn2", "c3", "", "", "", pts_str([(1065, 688), (1065, 735), (240, 735), (240, 686)])],
        ["EDGE", "r15", "ControlFlow", "c3", "f0", "", "", "", ""],
    ]
    return rows


def d10_state_order(prefix: str, save_vpp: str) -> List[List[object]]:
    rows: List[List[object]] = [
        ["BUILD_UML", "10-state-order-payment", "STATE_DIAGRAM", f"{prefix} | 10 - State Machine: Order Fulfilment Lifecycle", f"{prefix}_10_State_Order", save_vpp],
        ["NODE", "st_init", "InitialPseudoState", "", 55, 75, 22, 22, "", ""],
        ["NODE", "st_pend", "State2", "PendingPayment", 210, 55, 200, 64, "", ""],
        ["NODE", "st_conf", "State2", "Confirmed", 600, 55, 200, 64, "", ""],
        ["NODE", "st_pack", "State2", "Packing", 600, 225, 200, 64, "", ""],
        ["NODE", "st_ship", "State2", "Shipped", 600, 395, 200, 64, "", ""],
        ["NODE", "st_deliv", "State2", "Delivered", 600, 565, 200, 64, "", ""],
        ["NODE", "st_canc", "State2", "Cancelled", 210, 225, 200, 64, "", ""],
        ["NODE", "st_exp", "State2", "Expired", 210, 395, 200, 64, "", ""],
        ["NODE", "st_fail", "State2", "DeliveryFailed", 210, 565, 200, 64, "", ""],
        ["NODE", "st_fin", "FinalState2", "", 687, 710, 26, 26, "", ""],
        # Transitions
        ["EDGE", "t0", "Transition2", "st_init", "st_pend", "placeOrderAtomic()", "", "", pts_str([(77, 86), (210, 86)])],
        ["EDGE", "t1", "Transition2", "st_pend", "st_conf", "verifiedPaymentCapture", "", "", pts_str([(410, 87), (600, 87)])],
        ["EDGE", "t2", "Transition2", "st_conf", "st_pack", "startPacking() [version lock]", "", "", pts_str([(700, 119), (700, 225)])],
        ["EDGE", "t3", "Transition2", "st_pack", "st_ship", "dispatchShipment() [consume stock]", "", "", pts_str([(700, 289), (700, 395)])],
        ["EDGE", "t4", "Transition2", "st_ship", "st_deliv", "verifiedCarrierDelivered", "", "", pts_str([(700, 459), (700, 565)])],
        ["EDGE", "t5", "Transition2", "st_deliv", "st_fin", "returnWindowClosed (14d)", "", "", pts_str([(700, 629), (700, 710)])],
        ["EDGE", "t6", "Transition2", "st_pend", "st_canc", "cancelOrder() [release holds]", "", "", pts_str([(310, 119), (310, 225)])],
        ["EDGE", "t7", "Transition2", "st_conf", "st_canc", "cancelOrder() [refund + release]", "", "", pts_str([(600, 102), (505, 102), (505, 257), (410, 257)])],
        ["EDGE", "t8", "Transition2", "st_pend", "st_exp", "holdExpired(>15m)\n[release holds]", "", "", pts_str([(210, 105), (90, 105), (90, 427), (210, 427)])],
        ["EDGE", "t9", "Transition2", "st_ship", "st_fail", "closeDeliveryFailure() [full refund]", "", "", pts_str([(600, 442), (505, 442), (505, 597), (410, 597)])],
    ]
    return rows


def build_sequence(export_base: str, title: str, pkg: str, save_vpp: str,
                   participants: List[Tuple[str, str]],
                   messages: List[Tuple[str, str, str, str, str]],
                   fragments: List[Tuple[str, str, str, int, int, str, int]] = ()) -> List[List[object]]:
    """
    messages: (src, dst, label, kind['call'|'reply'|'async'], opKey_or_empty)
    fragments: (opKey, operator, guard1, first_msg_1idx, last_msg_1idx, guard2_or_empty, split_after_msg_1idx)
    """
    rows: List[List[object]] = [["BUILD_UML", export_base, "INTERACTION_DIAGRAM", title, pkg, save_vpp]]
    w, step = 225, 275
    row_step = 66
    n_msgs = len(messages)
    total_h = 155 + n_msgs * row_step
    centres = {}
    for idx, (k, name) in enumerate(participants):
        x = 50 + idx * step
        centres[k] = x + w // 2
        rows.append(["NODE", k, "InteractionLifeLine", name, x, 28, w, total_h, "", ""])

    frag_w = (len(participants) - 1) * step + w - 20
    for opKey, opType, g1, m_first, m_last, g2, split_after in fragments:
        y_first = 122 + (m_first - 1) * row_step
        y_last = 122 + (m_last - 1) * row_step
        fy = y_first - 42
        fh = (y_last - fy) + 26
        split_off = ((122 + (split_after - 1) * row_step) - fy + 26) if g2 else 0
        rows.append(["FRAG", opKey, opType, g1, 60, fy, frag_w, fh, g2, str(split_off) if split_off else ""])

    for num, (src, dst, label, kind, opk) in enumerate(messages, 1):
        y = 122 + (num - 1) * row_step
        seq_spec = f"{num}@{opk}" if opk else str(num)
        if src == dst:
            cx = centres[src]
            p = pts_str([(cx, y), (cx + 55, y), (cx + 55, y + 22), (cx, y + 22)])
        else:
            p = pts_str([(centres[src], y), (centres[dst], y)])
        rows.append(["EDGE", f"m{num}", "Message", src, dst, label, kind, seq_spec, p])
    return rows


def d11_seq_checkout(prefix: str, save_vpp: str) -> List[List[object]]:
    return build_sequence(
        "11-sequence-checkout",
        f"{prefix} | 11 - Sequence: UC04 Checkout & Atomic Order Placement",
        f"{prefix}_11_Seq_Checkout", save_vpp,
        [
            ("ctrl", "ctrl:CheckoutController"),
            ("svc",  "svc:CheckoutOrderService"),
            ("repo", "repo:ICartOrderRepository"),
            ("inv",  "inv:IInventoryRepository"),
            ("uow",  "uow:IUnitOfWork"),
        ],
        [
            ("ctrl", "svc",  "placeOrderAtomic(custId, cmd)", "call", ""),
            ("svc",  "uow",  "begin()", "call", ""),
            ("svc",  "repo", "findOrderByKey(custId, cmd.requestKey)", "call", "f1"),
            ("repo", "svc",  "existingOrder or null", "reply", "f1"),
            ("svc",  "repo", "findCartByCustomer(custId)", "call", ""),
            ("repo", "svc",  "cart + lines (verify quoteHash)", "reply", ""),
            ("svc",  "inv",  "lockBalancesSorted(skus)", "call", "f2"),
            ("inv",  "svc",  "balances (verify available >= qty)", "reply", "f2"),
            ("svc",  "inv",  "saveReservation(15m hold per SKU)", "call", "f2"),
            ("svc",  "repo", "saveOrder(order, lines, snapshot)", "call", ""),
            ("svc",  "uow",  "enqueueOutbox(CreatePaymentCmd)", "call", ""),
            ("svc",  "uow",  "commit()", "call", ""),
            ("svc",  "ctrl", "Order(PendingPayment)", "reply", ""),
        ],
        [
            ("f1", "OPT", "idempotency check: replay if requestKey already committed", 3, 4, "", 0),
            ("f2", "LOOP", "for each SKU in sorted lock order (BR03)", 7, 9, "", 0),
        ],
    )


def d12_seq_payment(prefix: str, save_vpp: str) -> List[List[object]]:
    return build_sequence(
        "12-sequence-payment-webhook",
        f"{prefix} | 12 - Sequence: UC05 Payment Reconciliation & Compensation",
        f"{prefix}_12_Seq_Payment", save_vpp,
        [
            ("prov", "provider:PaymentProvider"),
            ("ctrl", "ctrl:PaymentWebhookController"),
            ("svc",  "svc:PaymentReconciliationService"),
            ("gw",   "gw:IPaymentGateway"),
            ("uow",  "uow:IUnitOfWork"),
        ],
        [
            ("prov", "ctrl", "POST webhook(rawPayload, signature)", "call", ""),
            ("ctrl", "svc",  "ingestWebhook(provider, raw, sig)", "call", ""),
            ("svc",  "gw",   "verifyWebhook(raw, sig)", "call", ""),
            ("gw",   "svc",  "verified = true", "reply", ""),
            ("svc",  "uow",  "persist InboxEvent (dedup by eventId) & commit()", "call", ""),
            ("ctrl", "prov", "200 OK durable receipt", "reply", ""),
            ("svc",  "uow",  "begin() & lock Order + Payment", "call", ""),
            ("svc",  "svc",  "Order.markPaid() & Payment.markSucceeded()", "call", "f_alt"),
            ("svc",  "uow",  "enqueueOutbox(CompensateRefundCmd)", "call", "f_alt_2"),
            ("svc",  "uow",  "mark InboxEvent Done & commit()", "call", ""),
        ],
        [
            ("f_alt", "ALT", "Order.status == PendingPayment & !expired", 8, 9, "Order.status == Expired (late capture -> BR03)", 8),
        ],
    )


def d13_seq_return(prefix: str, save_vpp: str) -> List[List[object]]:
    return build_sequence(
        "13-sequence-return-refund",
        f"{prefix} | 13 - Sequence: UC13-14 Return Inspection, Exchange & Refund",
        f"{prefix}_13_Seq_Return", save_vpp,
        [
            ("ctrl", "ctrl:AfterSalesController"),
            ("svc",  "svc:ReturnRemedyService"),
            ("rrep", "repo:IReturnRefundRepository"),
            ("inv",  "inv:IInventoryRepository"),
            ("uow",  "uow:IUnitOfWork"),
        ],
        [
            ("ctrl", "svc",  "inspectReturn(dto: ReturnInspectionDTO)", "call", ""),
            ("svc",  "uow",  "begin()", "call", ""),
            ("svc",  "rrep", "saveInspection(insp) [validate saleable <= accepted]", "call", ""),
            ("svc",  "inv",  "recordMovement(+saleableQty, +damagedQty)", "call", ""),
            ("svc",  "uow",  "commit()", "call", ""),
            ("ctrl", "svc",  "issueRemedy(returnId, remedyKind)", "call", ""),
            ("svc",  "uow",  "begin()", "call", ""),
            ("svc",  "inv",  "lock & reserve replacementSku (same price BR11)", "call", "f_rem"),
            ("svc",  "rrep", "saveRemedy(ExchangeRemedy)", "call", "f_rem"),
            ("svc",  "rrep", "saveRemedy(RefundRemedy + RefundAllocations)", "call", "f_rem_2"),
            ("svc",  "uow",  "enqueueOutbox(ExecuteRefundCmd)", "call", "f_rem_2"),
            ("svc",  "uow",  "commit()", "call", ""),
            ("svc",  "ctrl", "ReturnRemedy", "reply", ""),
        ],
        [
            ("f_rem", "ALT", "remedyKind == EXCHANGE", 8, 11, "remedyKind == REFUND (BR12 cap check)", 9),
        ],
    )


def d14_seq_ai(prefix: str, save_vpp: str) -> List[List[object]]:
    return build_sequence(
        "14-sequence-ai-discovery",
        f"{prefix} | 14 - Sequence: UC19-21 Multimodal AI Search & Policy Advice",
        f"{prefix}_14_Seq_AI", save_vpp,
        [
            ("ctrl", "ctrl:AIAdvisorController"),
            ("svc",  "svc:AIDiscoveryAdviceService"),
            ("enc",  "ai:IMultimodalSearchEngine"),
            ("cat",  "repo:ICatalogueRepository"),
        ],
        [
            ("ctrl", "svc",  "hybridSearch(q: SearchQueryDTO)", "call", ""),
            ("svc",  "enc",  "transcribeVoice(audio) / encodeImage(img)", "call", "f_mod"),
            ("enc",  "svc",  "normalizedQuery & embedding vector", "reply", "f_mod"),
            ("svc",  "cat",  "findEligibleProducts(filters) [published & active]", "call", ""),
            ("cat",  "svc",  "live eligible SKUs with available stock", "reply", ""),
            ("svc",  "svc",  "rankByHybridSimilarity(vector, liveSKUs)", "call", ""),
            ("svc",  "ctrl", "ranked eligible List<Product>", "reply", ""),
            ("ctrl", "svc",  "askPolicyAdvice(customerId, question)", "call", ""),
            ("svc",  "enc",  "answerGrounded(question, approvedPolicies)", "call", ""),
            ("enc",  "svc",  "AdviceResponseDTO(answer, citations, handoff)", "reply", ""),
            ("svc",  "ctrl", "AdviceResponseDTO", "reply", ""),
        ],
        [
            ("f_mod", "OPT", "q.modality in (VOICE, IMAGE)", 2, 3, "", 0),
        ],
    )


def d15_component(prefix: str, save_vpp: str) -> List[List[object]]:
    rows: List[List[object]] = [
        ["BUILD_UML", "15-component-diagram", "COMPONENT_DIAGRAM", f"{prefix} | 15 - Component Architecture Diagram", f"{prefix}_15_Component", save_vpp],
        ["NODE", "ui",   "Component", "Storefront & Staff Web UI\n(React + TypeScript)", 40, 45, 250, 88, "", ""],
        ["NODE", "api",  "Component", "Presentation Controllers\n(FastAPI / REST Endpoints)", 465, 45, 260, 88, "", ""],
        ["NODE", "app",  "Component", "Application Services &\nDomain Core (Clean Arch)", 465, 220, 260, 92, "", ""],
        ["NODE", "wrk",  "Component", "Async Outbox / Inbox\nWorker Process", 880, 220, 255, 92, "", ""],
        ["NODE", "db",   "Component", "SQL Repositories &\nUnitOfWork (PostgreSQL/SQLite)", 465, 415, 260, 92, "", ""],
        ["NODE", "ai",   "Component", "Multimodal AI Adapter\n(CLIP / PhoWhisper / RAG)", 40, 220, 250, 92, "", ""],
        ["NODE", "pay",  "Component", "Payment Gateway Adapter\n(Stripe / VNPay)", 880, 415, 255, 88, "", ""],
        ["NODE", "car",  "Component", "Shipping Carrier Adapter\n(GHN Webhooks)", 880, 45, 255, 88, "", ""],
        ["EDGE", "c1", "Dependency", "ui",  "api", "HTTPS / JSON", "", "", pts_str([(290, 89), (465, 89)])],
        ["EDGE", "c2", "Dependency", "api", "app", "DTO calls", "", "", pts_str([(595, 133), (595, 220)])],
        ["EDGE", "c3", "Dependency", "app", "db",  "IUnitOfWork / Ports", "", "", pts_str([(595, 312), (595, 415)])],
        ["EDGE", "c4", "Dependency", "app", "ai",  "IMultimodalSearchEngine", "", "", pts_str([(465, 266), (290, 266)])],
        ["EDGE", "c5", "Dependency", "wrk", "db",  "Claim Outbox/Inbox", "", "", pts_str([(880, 285), (805, 285), (805, 461), (725, 461)])],
        ["EDGE", "c6", "Dependency", "wrk", "pay", "IPaymentGateway", "", "", pts_str([(1007, 312), (1007, 415)])],
        ["EDGE", "c7", "Dependency", "wrk", "car", "ICarrierGateway", "", "", pts_str([(1007, 220), (1007, 133)])],
        ["EDGE", "c8", "Dependency", "car", "api", "Signed webhook", "", "", pts_str([(880, 89), (725, 89)])],
    ]
    return rows


def d16_deployment(prefix: str, save_vpp: str) -> List[List[object]]:
    rows: List[List[object]] = [
        ["BUILD_UML", "16-deployment-diagram", "DEPLOYMENT", f"{prefix} | 16 - Deployment Topology Diagram", f"{prefix}_16_Deployment", save_vpp],
        ["NODE", "n_cli",  "Node", "Client Device\n(Web / Mobile Browser)", 45, 45, 245, 105, "", ""],
        ["NODE", "n_edge", "Node", "Edge Reverse Proxy\n(TLS 1.3 / WAF / Rate Limit)", 420, 45, 260, 105, "", ""],
        ["NODE", "n_app",  "Node", "Application Host\n(FastAPI + Clean Core)", 820, 45, 260, 105, "", ""],
        ["NODE", "n_bak",  "Node", "Encrypted Backup Vault\n(WAL Archive & Snapshots)", 45, 275, 245, 105, "", ""],
        ["NODE", "n_db",   "Node", "Relational Database Node\n(PostgreSQL 16 / SQLite Demo)", 420, 275, 260, 105, "", ""],
        ["NODE", "n_wrk",  "Node", "Background Worker Host\n(Outbox/Inbox + AI Indexer)", 820, 275, 260, 105, "", ""],
        ["NODE", "n_ext",  "Node", "External Provider Clouds\n(Stripe / VNPay / GHN / LLM)", 820, 495, 260, 105, "", ""],
        ["EDGE", "d1", "Association", "n_cli", "n_edge", "HTTPS", "", "", pts_str([(290, 97), (420, 97)])],
        ["EDGE", "d2", "Association", "n_edge", "n_app", "HTTP/2 internal", "", "", pts_str([(680, 97), (820, 97)])],
        ["EDGE", "d3", "Association", "n_app", "n_db", "SQL / TLS", "", "", pts_str([(820, 128), (750, 128), (750, 310), (680, 310)])],
        ["EDGE", "d4", "Association", "n_wrk", "n_db", "SQL / TLS", "", "", pts_str([(820, 342), (680, 342)])],
        ["EDGE", "d5", "Association", "n_db", "n_bak", "Encrypted WAL\n& backup", "", "", pts_str([(420, 327), (290, 327)])],
        ["EDGE", "d6", "Association", "n_wrk", "n_ext", "HTTPS API (Idempotent)", "", "", pts_str([(950, 380), (950, 495)])],
        # Route Signed HTTPS Webhooks cleanly around the far-right outer lane -> top of Edge Proxy (ZERO crossings!)
        ["EDGE", "d7", "Association", "n_ext", "n_edge", "Signed HTTPS Webhooks", "", "", pts_str([(1080, 547), (1145, 547), (1145, 16), (550, 16), (550, 45)])],
    ]
    return rows


def run_for_edition(vpp_path: Path, export_dir: Path, prefix: str):
    print(f"\n=== Building 12 Behavioral & System Diagrams for {prefix} ({vpp_path.name}) ===", flush=True)
    vp.send_vp_job([["OPEN", str(vpp_path)]])
    vp.send_vp_job([["SET_EXPORT_DIR", str(export_dir)]])
    sv = str(vpp_path)
    builders = [
        d05_context, d06_use_case_general, d07_use_case_customer_ai,
        d08_activity_checkout, d09_activity_return, d10_state_order,
        d11_seq_checkout, d12_seq_payment, d13_seq_return, d14_seq_ai,
        d15_component, d16_deployment,
    ]
    for fn in builders:
        rows = fn(prefix, sv)
        res = vp.send_vp_job(rows)
        print(" ", res, flush=True)
    vp.send_vp_job([["SAVE", sv]])
    print(f"Saved {vpp_path.name} cleanly!", flush=True)


def main():
    v6_vpp = vp.ROOT / "v6" / "diagrams" / "AtelierFashion_V6.vpp"
    v6_dir = vp.ROOT / "v6" / "diagrams"
    core_vpp = vp.ROOT / "v6-core" / "diagrams" / "AtelierFashion_V6_Core.vpp"
    core_dir = vp.ROOT / "v6-core" / "diagrams"

    targets = set(sys.argv[1:]) if len(sys.argv) > 1 else {"v6", "v6-core"}
    if "v6" in targets:
        run_for_edition(v6_vpp, v6_dir, "V6")
    if "v6-core" in targets:
        run_for_edition(core_vpp, core_dir, "Core")


if __name__ == "__main__":
    main()
