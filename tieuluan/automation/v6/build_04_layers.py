"""
Build Diagram 4: Unified Layered Architecture Diagram (Atelier Fashion E-Commerce).
5-Layer Clean / Hexagonal Architecture in native Visual Paradigm UML Packages:
  - L1 presentation.controller (10 REST/API Controllers with typed endpoints)
  - L2 application.service     (10 Application Services + OutboxInboxWorker)
  - L3 application.port        (12 <<interface>> Repository & External Gateway Ports)
  - L4 infrastructure.adapter  (13 Concrete SQL & External Provider Adapters realizing L3)
  - L5a application.dto        (8 Runtime <<DTO>> / Command / Principal objects)
  - L5b domain                 (Compact <<ORM Persistable>> Domain Model with internal inheritance, 0 outgoing deps)
Strict downward-only dependencies + Dependency Inversion Principle + zero box crossings.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict, List, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vp_engine as vp

EXPORT_BASE = "04-layer-diagram"
DIAGRAM_TITLE = "V6 | 04 - Layered Architecture Diagram"
MODEL_PKG = "V6_04_Layered_Architecture"

# Colors: subtle harmonious pastel package backgrounds + crisp class cards
PKG_COLORS = {
    "pkg_l1":     "#D6EAF8",  # Presentation blue tint
    "pkg_l2":     "#D1F2EB",  # Application teal tint
    "pkg_l3":     "#FCF3CF",  # Port contract warm amber tint
    "pkg_l4":     "#D5F5E3",  # Infrastructure mint tint
    "pkg_dto":    "#EBDEF0",  # Runtime DTO soft lavender tint
    "pkg_domain": "#D4E6F1",  # Domain core slate-blue tint
}
CLS_COLORS = {
    "pkg_l1":     "#AED6F1",
    "pkg_l2":     "#A3E4D7",
    "pkg_l3":     "#F9E79F",
    "pkg_l4":     "#A9DFBF",
    "pkg_dto":    "#D7BDE2",
    "pkg_domain": "#A9CCE3",
}

# 11 aligned columns across L1..L4 so adjacent-layer arrows are short, vertical, and crystal clear!
# Each class: (key, name, pkg, col, abstract, stereos, attrs, ops, hide_members)
L1_CONTROLLERS = [
    ("AuthController", "AuthController", "pkg_l1", 0, False, ["controller"], [], [
        ("+", "register", "Account", "email:String;pw:String"),
        ("+", "login", "Principal", "email:String;pw:String"),
        ("+", "setupMfa", "String", "userId:long"),
        ("+", "manageAddress", "Address", "p:Principal;dto:Address"),
    ]),
    ("CatalogueController", "CatalogueController", "pkg_l1", 1, False, ["controller"], [], [
        ("+", "listProducts", "List<Product>", "cat:String;size:String"),
        ("+", "getProductDetail", "Product", "slug:String"),
        ("+", "saveProduct", "Product", "p:Principal;dto:Product"),
        ("+", "manageSizeChart", "SizeChart", "p:Principal;chart:SizeChart"),
    ]),
    ("CartController", "CartController", "pkg_l1", 2, False, ["controller"], [], [
        ("+", "getCart", "Cart", "p:Principal"),
        ("+", "updateCartLine", "Cart", "p:Principal;sku:String;qty:int"),
        ("+", "applyVoucher", "Money", "p:Principal;code:String"),
        ("+", "toggleWishlist", "Wishlist", "p:Principal;sku:String"),
    ]),
    ("CheckoutController", "CheckoutController", "pkg_l1", 3, False, ["controller"], [], [
        ("+", "requestQuote", "CheckoutQuoteDTO", "p:Principal;addrId:long"),
        ("+", "placeOrder", "Order", "p:Principal;cmd:PlaceOrderCommand"),
        ("+", "cancelOrder", "Order", "p:Principal;orderId:long"),
        ("+", "trackOrder", "Order", "p:Principal;orderId:long"),
    ]),
    ("PaymentWebhookController", "PaymentWebhookController", "pkg_l1", 4, False, ["controller"], [], [
        ("+", "handleStripeWebhook", "void", "raw:String;sig:String"),
        ("+", "handleVnPayCallback", "void", "dto:PaymentWebhookDTO"),
        ("+", "reconcilePayment", "Payment", "p:Principal;payId:long"),
    ]),
    ("WarehouseController", "WarehouseController", "pkg_l1", 5, False, ["controller"], [], [
        ("+", "receiveStock", "StockMovement", "p:Principal;sku:String;qty:int"),
        ("+", "adjustInventory", "StockMovement", "p:Principal;sku:String;delta:int"),
        ("+", "createPurchaseOrder", "PurchaseOrder", "p:Principal;po:PurchaseOrder"),
        ("+", "startPacking", "Order", "p:Principal;orderId:long"),
    ]),
    ("FulfilmentController", "FulfilmentController", "pkg_l1", 6, False, ["controller"], [], [
        ("+", "dispatchShipment", "Shipment", "p:Principal;orderId:long"),
        ("+", "handleCarrierWebhook", "void", "raw:String;sig:String"),
        ("+", "receiveCarrierReturn", "void", "p:Principal;orderId:long"),
    ]),
    ("AfterSalesController", "AfterSalesController", "pkg_l1", 7, False, ["controller"], [], [
        ("+", "requestReturn", "ReturnRequest", "p:Principal;orderId:long"),
        ("+", "decideReturn", "ReturnRequest", "p:Principal;retId:long"),
        ("+", "inspectReturn", "Inspection", "p:Principal;dto:ReturnInspectionDTO"),
        ("+", "issueRemedy", "ReturnRemedy", "p:Principal;retId:long;kind:String"),
    ]),
    ("EngagementController", "EngagementController", "pkg_l1", 8, False, ["controller"], [], [
        ("+", "submitReview", "Review", "p:Principal;lineId:long;rating:int"),
        ("+", "moderateReview", "Review", "p:Principal;revId:long;pub:boolean"),
        ("+", "openSupportTicket", "SupportTicket", "p:Principal;subject:String"),
        ("+", "getLoyaltySummary", "LoyaltyAccount", "p:Principal"),
    ]),
    ("AIAdvisorController", "AIAdvisorController", "pkg_l1", 9, False, ["controller"], [], [
        ("+", "searchMultimodal", "List<Product>", "q:SearchQueryDTO"),
        ("+", "recommendSimilar", "List<Product>", "productId:long;limit:int"),
        ("+", "askPolicyAdvice", "AdviceResponseDTO", "p:Principal;query:String"),
        ("+", "submitAIFeedback", "void", "p:Principal;helpful:boolean"),
    ]),
    ("AdminReportController", "AdminReportController", "pkg_l1", 10, False, ["controller"], [], [
        ("+", "getSalesReport", "SalesReportDTO", "p:Principal;from:Timestamp"),
        ("+", "provisionStaff", "StaffMember", "p:Principal;email:String"),
        ("+", "listAuditLogs", "List<AuditEvent>", "p:Principal;limit:int"),
        ("+", "retryFailedJob", "void", "p:Principal;outboxId:long"),
    ]),
]

L2_SERVICES = [
    ("AuthAccountService", "AuthAccountService", "pkg_l2", 0, False, ["service"], [], [
        ("+", "registerCustomer", "Customer", "email:String;pw:String"),
        ("+", "authenticate", "Principal", "email:String;pw:String"),
        ("+", "verifyMfaTotp", "boolean", "accountId:long;code:String"),
        ("+", "saveAddress", "Address", "custId:long;addr:Address"),
    ]),
    ("CatalogueMerchandisingService", "CatalogueMerchandisingService", "pkg_l2", 1, False, ["service"], [], [
        ("+", "browseEligible", "List<Product>", "cat:String;size:String"),
        ("+", "publishProduct", "Product", "prod:Product;actorId:long"),
        ("+", "manageCollections", "Collection", "col:Collection"),
        ("+", "resolveSizeMatch", "String", "chartId:long;profile:BodyProfile"),
    ]),
    ("CartPricingService", "CartPricingService", "pkg_l2", 2, False, ["service"], [], [
        ("+", "updateLine", "Cart", "custId:long;sku:String;qty:int"),
        ("+", "validateVoucher", "Money", "custId:long;code:String"),
        ("+", "buildQuote", "CheckoutQuoteDTO", "custId:long;addrId:long"),
    ]),
    ("CheckoutOrderService", "CheckoutOrderService", "pkg_l2", 3, False, ["service"], [], [
        ("+", "placeOrderAtomic", "Order", "custId:long;cmd:PlaceOrderCommand"),
        ("+", "expireUnpaidHolds", "int", "now:Timestamp"),
        ("+", "cancelOrder", "Order", "orderId:long;actorId:long"),
    ]),
    ("PaymentReconciliationService", "PaymentReconciliationService", "pkg_l2", 4, False, ["service"], [], [
        ("+", "ingestWebhook", "InboxEvent", "provider:String;raw:String"),
        ("+", "applyPaymentEvent", "Payment", "inboxId:long"),
        ("+", "compensateLatePay", "RefundRemedy", "paymentId:long"),
    ]),
    ("InventoryProcurementService", "InventoryProcurementService", "pkg_l2", 5, False, ["service"], [], [
        ("+", "receiveGoods", "StockMovement", "sku:String;qty:int;ref:String"),
        ("+", "adjustDamagedStock", "StockMovement", "sku:String;delta:int"),
        ("+", "approvePurchaseOrder", "PurchaseOrder", "poId:long;actorId:long"),
        ("+", "startPacking", "Order", "orderId:long;actorId:long"),
    ]),
    ("FulfilmentCarrierService", "FulfilmentCarrierService", "pkg_l2", 6, False, ["service"], [], [
        ("+", "dispatchOrder", "Shipment", "orderId:long;carrierId:long"),
        ("+", "applyCarrierEvent", "Shipment", "inboxId:long"),
        ("+", "closeDeliveryFailure", "Order", "orderId:long;actorId:long"),
    ]),
    ("ReturnRemedyService", "ReturnRemedyService", "pkg_l2", 7, False, ["service"], [], [
        ("+", "submitReturn", "ReturnRequest", "orderId:long;lines:List"),
        ("+", "inspectReturn", "Inspection", "dto:ReturnInspectionDTO"),
        ("+", "allocateExchange", "ExchangeRemedy", "retLineId:long;sku:String"),
        ("+", "commitRefund", "RefundRemedy", "retId:long;opKey:String"),
    ]),
    ("LoyaltySupportService", "LoyaltySupportService", "pkg_l2", 8, False, ["service"], [], [
        ("+", "earnOrderPoints", "LoyaltyTransaction", "orderId:long"),
        ("+", "moderateReview", "Review", "revId:long;pub:boolean"),
        ("+", "resolveTicket", "SupportTicket", "ticketId:long;note:String"),
        ("+", "dispatchNotice", "Notification", "custId:long;msg:String"),
    ]),
    ("AIDiscoveryAdviceService", "AIDiscoveryAdviceService", "pkg_l2", 9, False, ["service"], [], [
        ("+", "hybridSearch", "List<Product>", "q:SearchQueryDTO"),
        ("+", "recommendAlternatives", "List<Product>", "productId:long"),
        ("+", "answerPolicyQuestion", "AdviceResponseDTO", "query:String"),
        ("+", "rebuildSearchIndex", "SearchIndex", ""),
    ]),
    ("OutboxAdminService", "OutboxAdminService", "pkg_l2", 10, False, ["service"], [], [
        ("+", "processOutboxBatch", "int", "limit:int"),
        ("+", "processInboxBatch", "int", "limit:int"),
        ("+", "generateReports", "SalesReportDTO", "from:Timestamp;to:Timestamp"),
        ("+", "auditAction", "AuditEvent", "actorId:long;action:String"),
    ]),
]

L3_PORTS = [
    ("IAccountRepository", "IAccountRepository", "pkg_l3", 0, True, ["interface"], [], [
        ("+", "findByEmail", "Account", "email:String"),
        ("+", "saveAccount", "Account", "acc:Account"),
        ("+", "saveSession", "SessionToken", "tok:SessionToken"),
    ]),
    ("ICatalogueRepository", "ICatalogueRepository", "pkg_l3", 1, True, ["interface"], [], [
        ("+", "findEligibleProducts", "List<Product>", "filters:Map"),
        ("+", "findVariantBySku", "ProductVariant", "sku:String"),
        ("+", "saveProduct", "Product", "prod:Product"),
    ]),
    ("ICartOrderRepository", "ICartOrderRepository", "pkg_l3", 2, True, ["interface"], [], [
        ("+", "findCartByCustomer", "Cart", "custId:long"),
        ("+", "findOrderByKey", "Order", "custId:long;key:String"),
        ("+", "saveOrder", "Order", "order:Order"),
    ]),
    ("IUnitOfWork", "IUnitOfWork", "pkg_l3", 3, True, ["interface"], [], [
        ("+", "begin", "void", ""),
        ("+", "commit", "void", ""),
        ("+", "rollback", "void", ""),
        ("+", "enqueueOutbox", "void", "cmd:OutboxCommand"),
    ]),
    ("IPaymentGateway", "IPaymentGateway", "pkg_l3", 4, True, ["interface"], [], [
        ("+", "createSession", "String", "pay:Payment;ord:Order"),
        ("+", "executeRefund", "String", "refund:RefundRemedy"),
        ("+", "verifyWebhook", "boolean", "raw:String;sig:String"),
    ]),
    ("IInventoryRepository", "IInventoryRepository", "pkg_l3", 5, True, ["interface"], [], [
        ("+", "lockBalancesSorted", "List<InventoryBalance>", "skus:List<String>"),
        ("+", "saveReservation", "StockReservation", "res:StockReservation"),
        ("+", "recordMovement", "StockMovement", "mov:StockMovement"),
    ]),
    ("ICarrierGateway", "ICarrierGateway", "pkg_l3", 6, True, ["interface"], [], [
        ("+", "registerShipment", "String", "ord:Order;opKey:String"),
        ("+", "verifyCallback", "boolean", "raw:String;sig:String"),
    ]),
    ("IReturnRefundRepository", "IReturnRefundRepository", "pkg_l3", 7, True, ["interface"], [], [
        ("+", "saveReturnRequest", "ReturnRequest", "req:ReturnRequest"),
        ("+", "saveInspection", "Inspection", "insp:Inspection"),
        ("+", "saveRemedy", "ReturnRemedy", "rem:ReturnRemedy"),
    ]),
    ("IEngagementRepository", "IEngagementRepository", "pkg_l3", 8, True, ["interface"], [], [
        ("+", "saveLoyaltyTx", "LoyaltyTransaction", "tx:LoyaltyTransaction"),
        ("+", "saveReview", "Review", "rev:Review"),
        ("+", "saveSupportTicket", "SupportTicket", "tkt:SupportTicket"),
    ]),
    ("IMultimodalSearchEngine", "IMultimodalSearchEngine", "pkg_l3", 9, True, ["interface"], [], [
        ("+", "encodeTextImage", "float[]", "input:SearchQueryDTO"),
        ("+", "transcribeVoice", "String", "audio:byte[]"),
        ("+", "answerGrounded", "AdviceResponseDTO", "q:String;docs:List"),
    ]),
    ("INotificationAuditPort", "INotificationAuditPort", "pkg_l3", 10, True, ["interface"], [], [
        ("+", "sendNotification", "void", "notice:Notification"),
        ("+", "appendAudit", "AuditEvent", "ev:AuditEvent"),
        ("+", "claimPendingOutbox", "List<OutboxCommand>", "limit:int"),
    ]),
]

L4_ADAPTERS = [
    ("SqlAccountRepository", "SqlAccountRepository", "pkg_l4", 0, False, ["repository"], [], [
        ("+", "findByEmail", "Account", "email:String"),
        ("+", "saveAccount", "Account", "acc:Account"),
        ("+", "saveSession", "SessionToken", "tok:SessionToken"),
    ]),
    ("SqlCatalogueRepository", "SqlCatalogueRepository", "pkg_l4", 1, False, ["repository"], [], [
        ("+", "findEligibleProducts", "List<Product>", "filters:Map"),
        ("+", "findVariantBySku", "ProductVariant", "sku:String"),
        ("+", "saveProduct", "Product", "prod:Product"),
    ]),
    ("SqlCartOrderRepository", "SqlCartOrderRepository", "pkg_l4", 2, False, ["repository"], [], [
        ("+", "findCartByCustomer", "Cart", "custId:long"),
        ("+", "findOrderByKey", "Order", "custId:long;key:String"),
        ("+", "saveOrder", "Order", "order:Order"),
    ]),
    ("SqlAlchemyUnitOfWork", "SqlAlchemyUnitOfWork", "pkg_l4", 3, False, ["adapter"], [], [
        ("+", "begin", "void", ""),
        ("+", "commit", "void", ""),
        ("+", "rollback", "void", ""),
        ("+", "enqueueOutbox", "void", "cmd:OutboxCommand"),
    ]),
    ("StripeVnPayAdapter", "StripeVnPayAdapter", "pkg_l4", 4, False, ["adapter"], [], [
        ("+", "createSession", "String", "pay:Payment;ord:Order"),
        ("+", "executeRefund", "String", "refund:RefundRemedy"),
        ("+", "verifyWebhook", "boolean", "raw:String;sig:String"),
    ]),
    ("SqlInventoryRepository", "SqlInventoryRepository", "pkg_l4", 5, False, ["repository"], [], [
        ("+", "lockBalancesSorted", "List<InventoryBalance>", "skus:List<String>"),
        ("+", "saveReservation", "StockReservation", "res:StockReservation"),
        ("+", "recordMovement", "StockMovement", "mov:StockMovement"),
    ]),
    ("GhnCarrierAdapter", "GhnCarrierAdapter", "pkg_l4", 6, False, ["adapter"], [], [
        ("+", "registerShipment", "String", "ord:Order;opKey:String"),
        ("+", "verifyCallback", "boolean", "raw:String;sig:String"),
    ]),
    ("SqlReturnRefundRepository", "SqlReturnRefundRepository", "pkg_l4", 7, False, ["repository"], [], [
        ("+", "saveReturnRequest", "ReturnRequest", "req:ReturnRequest"),
        ("+", "saveInspection", "Inspection", "insp:Inspection"),
        ("+", "saveRemedy", "ReturnRemedy", "rem:ReturnRemedy"),
    ]),
    ("SqlEngagementRepository", "SqlEngagementRepository", "pkg_l4", 8, False, ["repository"], [], [
        ("+", "saveLoyaltyTx", "LoyaltyTransaction", "tx:LoyaltyTransaction"),
        ("+", "saveReview", "Review", "rev:Review"),
        ("+", "saveSupportTicket", "SupportTicket", "tkt:SupportTicket"),
    ]),
    ("ClipWhisperRagAdapter", "ClipWhisperRagAdapter", "pkg_l4", 9, False, ["adapter"], [], [
        ("+", "encodeTextImage", "float[]", "input:SearchQueryDTO"),
        ("+", "transcribeVoice", "String", "audio:byte[]"),
        ("+", "answerGrounded", "AdviceResponseDTO", "q:String;docs:List"),
    ]),
    ("SmtpOutboxAuditAdapter", "SmtpOutboxAuditAdapter", "pkg_l4", 10, False, ["adapter"], [], [
        ("+", "sendNotification", "void", "notice:Notification"),
        ("+", "appendAudit", "AuditEvent", "ev:AuditEvent"),
        ("+", "claimPendingOutbox", "List<OutboxCommand>", "limit:int"),
    ]),
]

# L5a: Runtime DTOs (left bottom package) — 2 rows x 4 cols
L5_DTOS = [
    ("Principal", "Principal", [("+", "accountId", "long"), ("+", "role", "StaffRole"), ("+", "mfaVerified", "boolean")]),
    ("CheckoutQuoteDTO", "CheckoutQuoteDTO", [("+", "quoteHash", "String"), ("+", "subtotal", "Money"), ("+", "shippingFee", "Money")]),
    ("PlaceOrderCommand", "PlaceOrderCommand", [("+", "requestKey", "String"), ("+", "quoteHash", "String"), ("+", "voucherCode", "String")]),
    ("PaymentWebhookDTO", "PaymentWebhookDTO", [("+", "provider", "String"), ("+", "eventId", "String"), ("+", "status", "PaymentStatus")]),
    ("ReturnInspectionDTO", "ReturnInspectionDTO", [("+", "returnLineId", "long"), ("+", "receivedQty", "int"), ("+", "saleableQty", "int")]),
    ("SearchQueryDTO", "SearchQueryDTO", [("+", "textQuery", "String"), ("+", "modality", "String"), ("+", "filters", "Map")]),
    ("AdviceResponseDTO", "AdviceResponseDTO", [("+", "answer", "String"), ("+", "citations", "List<String>"), ("+", "handoff", "boolean")]),
    ("SalesReportDTO", "SalesReportDTO", [("+", "grossVnd", "Money"), ("+", "refundVnd", "Money"), ("+", "netCashVnd", "Money")]),
]

# L5b: Compact Domain Model (right bottom package, zero outgoing dependencies, internal inheritance!)
# Organized in 4 clean compact rows inside `domain` package:
DOMAIN_GRID = [
    # Row 0: Core Entities & Ancestors
    [("dom_Account", "Account", True, "ORM Persistable"),
     ("dom_Address", "Address", False, "ORM Persistable"),
     ("dom_BodyProfile", "BodyProfile", False, "ORM Persistable"),
     ("dom_LoyaltyAccount", "LoyaltyAccount", False, "ORM Persistable"),
     ("dom_Category", "Category", False, "ORM Persistable"),
     ("dom_Collection", "Collection", False, "ORM Persistable"),
     ("dom_Product", "Product", True, "ORM Persistable"),
     ("dom_SizeChart", "SizeChart", False, "ORM Persistable"),
     ("dom_ProductVariant", "ProductVariant", False, "ORM Persistable"),
     ("dom_Warehouse", "Warehouse", False, "ORM Persistable")],

    # Row 1: Account & Product Subclasses + Inventory
    [("dom_Customer", "Customer", False, "ORM Persistable"),
     ("dom_StaffMember", "StaffMember", False, "ORM Persistable"),
     ("dom_Administrator", "Administrator", False, "ORM Persistable"),
     ("dom_Wishlist", "Wishlist", False, "ORM Persistable"),
     ("dom_Lookbook", "Lookbook", False, "ORM Persistable"),
     ("dom_ApparelGarment", "ApparelGarment", False, "ORM Persistable"),
     ("dom_FootwearItem", "FootwearItem", False, "ORM Persistable"),
     ("dom_FashionAccessory", "FashionAccessory", False, "ORM Persistable"),
     ("dom_InventoryBalance", "InventoryBalance", False, "ORM Persistable"),
     ("dom_StockReservation", "StockReservation", False, "ORM Persistable")],

    # Row 2: Commerce Core + Payment & ReturnRemedy Ancestors + Integration Entities
    [("dom_Cart", "Cart", False, "ORM Persistable"),
     ("dom_Voucher", "Voucher", False, "ORM Persistable"),
     ("dom_Order", "Order", False, "ORM Persistable"),
     ("dom_OrderLine", "OrderLine", False, "ORM Persistable"),
     ("dom_Payment", "Payment", True, "ORM Persistable"),
     ("dom_Shipment", "Shipment", False, "ORM Persistable"),
     ("dom_ReturnRequest", "ReturnRequest", False, "ORM Persistable"),
     ("dom_ReturnRemedy", "ReturnRemedy", True, "ORM Persistable"),
     ("dom_Inspection", "Inspection", False, "ORM Persistable"),
     ("dom_Money", "Money", False, "valueObject")],

    # Row 3: Payment & ReturnRemedy Subclasses + AI & Outbox/Audit
    [("dom_CardPayment", "CardPayment", False, "ORM Persistable"),
     ("dom_EWalletPayment", "EWalletPayment", False, "ORM Persistable"),
     ("dom_BankTransferPayment", "BankTransferPayment", False, "ORM Persistable"),
     ("dom_CashOnDelivery", "CashOnDelivery", False, "ORM Persistable"),
     ("dom_Review", "Review", False, "ORM Persistable"),
     ("dom_SupportTicket", "SupportTicket", False, "ORM Persistable"),
     ("dom_RefundRemedy", "RefundRemedy", False, "ORM Persistable"),
     ("dom_ExchangeRemedy", "ExchangeRemedy", False, "ORM Persistable"),
     ("dom_StoreCreditRemedy", "StoreCreditRemedy", False, "ORM Persistable"),
     ("dom_OutboxInbox", "OutboxCommand / Audit", False, "ORM Persistable")],
]

DOMAIN_INTERNAL_INHERITANCE = [
    ("dom_Account",      ["dom_Customer", "dom_StaffMember", "dom_Administrator"], "S"),
    ("dom_Product",      ["dom_ApparelGarment", "dom_FootwearItem", "dom_FashionAccessory"], "S"),
    ("dom_Payment",      ["dom_CardPayment", "dom_EWalletPayment", "dom_BankTransferPayment", "dom_CashOnDelivery"], "S"),
    ("dom_ReturnRemedy", ["dom_RefundRemedy", "dom_ExchangeRemedy", "dom_StoreCreditRemedy"], "S"),
]

# Inter-layer dependencies (strictly downward L1 -> L2, L2 -> L3; and L4 --|> L3 realizations!)
L1_TO_L2 = [(L1_CONTROLLERS[i][0], L2_SERVICES[i][0]) for i in range(11)]

L2_TO_L3 = [
    # Every service uses its aligned port + selected shared ports (IUnitOfWork, etc.)
    ("AuthAccountService",           "IAccountRepository"),
    ("AuthAccountService",           "IUnitOfWork"),
    ("CatalogueMerchandisingService","ICatalogueRepository"),
    ("CatalogueMerchandisingService","IUnitOfWork"),
    ("CartPricingService",           "ICartOrderRepository"),
    ("CartPricingService",           "ICatalogueRepository"),
    ("CheckoutOrderService",         "ICartOrderRepository"),
    ("CheckoutOrderService",         "IUnitOfWork"),
    ("CheckoutOrderService",         "IInventoryRepository"),
    ("PaymentReconciliationService", "IPaymentGateway"),
    ("PaymentReconciliationService", "IUnitOfWork"),
    ("InventoryProcurementService",  "IInventoryRepository"),
    ("InventoryProcurementService",  "IUnitOfWork"),
    ("FulfilmentCarrierService",     "ICarrierGateway"),
    ("FulfilmentCarrierService",     "IInventoryRepository"),
    ("ReturnRemedyService",          "IReturnRefundRepository"),
    ("ReturnRemedyService",          "IUnitOfWork"),
    ("ReturnRemedyService",          "IPaymentGateway"),
    ("LoyaltySupportService",        "IEngagementRepository"),
    ("LoyaltySupportService",        "INotificationAuditPort"),
    ("AIDiscoveryAdviceService",     "IMultimodalSearchEngine"),
    ("AIDiscoveryAdviceService",     "ICatalogueRepository"),
    ("OutboxAdminService",           "INotificationAuditPort"),
    ("OutboxAdminService",           "IPaymentGateway"),
    ("OutboxAdminService",           "ICarrierGateway"),
]

L4_REALIZES_L3 = [(L3_PORTS[i][0], L4_ADAPTERS[i][0]) for i in range(11)]


def build_measure_rows() -> List[List[object]]:
    rows: List[List[object]] = [
        ["BUILD_CLASS", EXPORT_BASE, DIAGRAM_TITLE, MODEL_PKG, "", "1", "1"]
    ]
    all_layers = L1_CONTROLLERS + L2_SERVICES + L3_PORTS + L4_ADAPTERS
    for idx, (k, name, pkg, col, is_abs, stereos, attrs, ops) in enumerate(all_layers):
        rows.append(["CLS", k, name, 40 + (idx % 11) * 300, 40 + (idx // 11) * 200, 260, 120, "", "1" if is_abs else "0", ",".join(stereos), CLS_COLORS[pkg], "0"])
        for vis, an, at in attrs:
            rows.append(["ATTR", k, vis, an, at, "", "0", "0"])
        for vis, on, ret, params in ops:
            rows.append(["OP", k, vis, on, ret, params, "1" if is_abs else "0", "0"])
    for idx, (k, name, attrs) in enumerate(L5_DTOS):
        rows.append(["CLS", k, name, 40 + idx * 240, 1000, 210, 100, "", "0", "DTO", CLS_COLORS["pkg_dto"], "0"])
        for vis, an, at in attrs:
            rows.append(["ATTR", k, vis, an, at, "", "0", "0"])
    return rows


def main():
    print(f"=== Building {DIAGRAM_TITLE} ===", flush=True)
    # Pass 1: Measure exact native VP dimensions of all Controllers, Services, Ports, Adapters & DTOs
    print("Pass 1: Native VP size measurement...", flush=True)
    print(" ", vp.send_vp_job(build_measure_rows()), flush=True)
    measured = vp.read_measured(EXPORT_BASE)
    print(f"  Measured {len(measured)} layer classifiers.", flush=True)

    # Compute 11 unified column widths across L1..L4 so vertical alignment is 100% razor-sharp!
    n_cols = 11
    col_gap = 46
    pkg_pad_x = 38
    pkg_header_h = 54
    pkg_pad_bot = 32
    layer_gaps = [110, 210, 110, 100]  # extra generous 210px routing corridor between L2 Services and L3 Ports!

    col_w = [220] * n_cols
    layer_lists = [L1_CONTROLLERS, L2_SERVICES, L3_PORTS, L4_ADAPTERS]
    layer_h = [110, 110, 110, 110]
    padded: Dict[str, Tuple[int, int]] = {}

    for li, llist in enumerate(layer_lists):
        for item in llist:
            k, col = item[0], item[3]
            mw, mh = measured.get(k, (250, 110))
            w = max(210, mw + 22)
            h = max(84, mh + 14)
            padded[k] = (w, h)
            col_w[col] = max(col_w[col], w)
            layer_h[li] = max(layer_h[li], h)

    outer_margin_x = 160  # dedicated outer corridors for package-level arrows!
    outer_margin_y = 70
    col_x = [outer_margin_x + pkg_pad_x]
    for c in range(n_cols - 1):
        col_x.append(col_x[-1] + col_w[c] + col_gap)
    full_pkg_w = (col_x[-1] + col_w[-1] + pkg_pad_x) - outer_margin_x

    # Stack L1, L2, L3, L4 vertically
    pkg_boxes: Dict[str, vp.Box] = {}
    cls_boxes: Dict[str, vp.Box] = {}
    cur_y = outer_margin_y
    pkg_keys = ["pkg_l1", "pkg_l2", "pkg_l3", "pkg_l4"]
    pkg_titles = {
        "pkg_l1": "L1 | presentation.controller",
        "pkg_l2": "L2 | application.service",
        "pkg_l3": "L3 | application.port",
        "pkg_l4": "L4 | infrastructure.adapter",
        "pkg_dto": "L5a | application.dto (Runtime Contracts)",
        "pkg_domain": "L5b | domain (Core Enterprise Domain Model — Zero Outgoing Dependencies)",
    }

    for li, (pk, llist) in enumerate(zip(pkg_keys, layer_lists)):
        ph = pkg_header_h + layer_h[li] + pkg_pad_bot
        pkg_boxes[pk] = vp.Box(pk, outer_margin_x, cur_y, full_pkg_w, ph)
        for item in llist:
            k, col = item[0], item[3]
            w, h = padded[k]
            x = col_x[col] + (col_w[col] - w) // 2
            y = cur_y + pkg_header_h + (layer_h[li] - h) // 2
            cls_boxes[k] = vp.Box(k, x, y, w, h)
        cur_y += ph + layer_gaps[li]

    # Bottom Layer L5: Left = application.dto (2 cols x 4 rows), Right = domain (10 cols x 4 rows)
    dto_y0 = cur_y
    dto_col_w = [220, 220]
    dto_row_h = [90] * 4
    for idx, (k, _, _) in enumerate(L5_DTOS):
        r, c = idx // 2, idx % 2
        mw, mh = measured.get(k, (230, 100))
        w, h = max(210, mw + 22), max(84, mh + 14)
        padded[k] = (w, h)
        dto_col_w[c] = max(dto_col_w[c], w)
        dto_row_h[r] = max(dto_row_h[r], h)

    dto_gap_x, dto_gap_y = 32, 34
    dto_pkg_w = pkg_pad_x * 2 + sum(dto_col_w) + dto_gap_x
    dto_pkg_h = pkg_header_h + sum(dto_row_h) + 3 * dto_gap_y + pkg_pad_bot

    # Right bottom package: domain (spans remaining width cleanly so right edge aligns with L1..L4!)
    dom_gap_pkg = 60
    dom_x0 = outer_margin_x + dto_pkg_w + dom_gap_pkg
    dom_pkg_w = (outer_margin_x + full_pkg_w) - dom_x0
    dom_cols = 10
    dom_cell_gap_x = 24
    dom_cell_w = (dom_pkg_w - 2 * pkg_pad_x - (dom_cols - 1) * dom_cell_gap_x) // dom_cols
    dom_cell_h = 56
    dom_row_gaps = [68, 42, 68]  # extra gap after Row 0 & Row 2 for internal inheritance buses!
    dom_pkg_h = max(dto_pkg_h, pkg_header_h + 4 * dom_cell_h + sum(dom_row_gaps) + pkg_pad_bot)
    # Match heights of L5a and L5b cleanly and vertically center DTO rows inside L5a!
    pkg_boxes["pkg_dto"] = vp.Box("pkg_dto", outer_margin_x, dto_y0, dto_pkg_w, dom_pkg_h)
    pkg_boxes["pkg_domain"] = vp.Box("pkg_domain", dom_x0, dto_y0, dom_pkg_w, dom_pkg_h)

    dto_content_h = sum(dto_row_h) + 3 * dto_gap_y
    dy = dto_y0 + pkg_header_h + max(0, (dom_pkg_h - pkg_header_h - pkg_pad_bot - dto_content_h) // 2)
    for r in range(4):
        dx = outer_margin_x + pkg_pad_x
        for c in range(2):
            k = L5_DTOS[r * 2 + c][0]
            w, h = padded[k]
            cls_boxes[k] = vp.Box(k, dx + (dto_col_w[c] - w) // 2, dy + (dto_row_h[r] - h) // 2, w, h)
            dx += dto_col_w[c] + dto_gap_x
        dy += dto_row_h[r] + dto_gap_y

    y_cur = dto_y0 + pkg_header_h + 10
    for r, row_items in enumerate(DOMAIN_GRID):
        x_cur = dom_x0 + pkg_pad_x
        for k, name, is_abs, stereo in row_items:
            cls_boxes[k] = vp.Box(k, x_cur, y_cur, dom_cell_w, dom_cell_h)
            x_cur += dom_cell_w + dom_cell_gap_x
        if r < len(dom_row_gaps):
            y_cur += dom_cell_h + dom_row_gaps[r]

    # Check zero sibling overlaps inside classes!
    overlaps = vp.check_box_overlaps(cls_boxes, margin=6)
    if overlaps:
        raise RuntimeError(f"Class box overlaps in layer diagram: {overlaps}")

    # Build clean orthogonal connectors!
    rel_rows: List[List[object]] = []

    # 1. L1 -> L2: dead-straight vertical downward <<call>> arrows (0 crossings!)
    for idx, (ctrl, svc) in enumerate(L1_TO_L2):
        fb, tb = cls_boxes[ctrl], cls_boxes[svc]
        x = fb.cx
        pts = vp.format_points([(x, fb.bottom), (x, tb.top)])
        rel_rows.append(["REL", f"l12_{idx}", "Dependency", ctrl, svc, "", "", "", "", "", "", "call", pts])

    # 2. L2 -> L3: clean staggered orthogonal channels in the dedicated L2-L3 horizontal corridor!
    l2_bot = pkg_boxes["pkg_l2"].bottom
    l3_top = pkg_boxes["pkg_l3"].top
    corr_y_top = l2_bot + 16
    corr_y_bot = l3_top - 16

    # Count outgoing per L2 service & incoming per L3 port for clean port spreading
    out_buckets: Dict[str, List[Tuple[int, int]]] = {}
    in_buckets: Dict[str, List[Tuple[int, int]]] = {}
    for idx, (svc, port) in enumerate(L2_TO_L3):
        out_buckets.setdefault(svc, []).append((cls_boxes[port].cx, idx))
        in_buckets.setdefault(port, []).append((cls_boxes[svc].cx, idx))
    out_ratio: Dict[int, float] = {}
    in_ratio: Dict[int, float] = {}
    for svc, items in out_buckets.items():
        items.sort()
        n = len(items)
        for pos, (_, idx) in enumerate(items):
            out_ratio[idx] = 0.5 if n == 1 else (0.22 + 0.56 * pos / (n - 1))
    for port, items in in_buckets.items():
        items.sort()
        n = len(items)
        for pos, (_, idx) in enumerate(items):
            in_ratio[idx] = 0.5 if n == 1 else (0.22 + 0.56 * pos / (n - 1))

    # Separate straight vertical (same col) vs cross-column edges
    cross_edges = []
    for idx, (svc, port) in enumerate(L2_TO_L3):
        fb, tb = cls_boxes[svc], cls_boxes[port]
        sx = int(fb.x + fb.w * out_ratio[idx])
        tx = int(tb.x + tb.w * in_ratio[idx])
        if abs(sx - tx) <= 12:
            mx = (sx + tx) // 2
            pts = vp.format_points([(mx, fb.bottom), (mx, tb.top)])
            rel_rows.append(["REL", f"l23_{idx}", "Dependency", svc, port, "", "", "", "", "", "", "use", pts])
        else:
            cross_edges.append((abs(sx - tx), idx, svc, port, sx, tx))

    # Stagger cross-column horizontal tracks evenly in the L2-L3 corridor!
    cross_edges.sort()
    n_cross = max(1, len(cross_edges))
    for rank, (_, idx, svc, port, sx, tx) in enumerate(cross_edges):
        fb, tb = cls_boxes[svc], cls_boxes[port]
        track_y = int(corr_y_top + (corr_y_bot - corr_y_top) * ((rank + 0.5) / n_cross))
        pts = vp.format_points(vp.simplify_orthogonal([(sx, fb.bottom), (sx, track_y), (tx, track_y), (tx, tb.top)]))
        rel_rows.append(["REL", f"l23_{idx}", "Dependency", svc, port, "", "", "", "", "", "", "use", pts])

    # 3. L4 --|> L3: dead-straight vertical upward Realization arrows (0 crossings!)
    for idx, (port, adap) in enumerate(L4_REALIZES_L3):
        pb, ab = cls_boxes[port], cls_boxes[adap]
        x = pb.cx
        pts = vp.format_points([(x, pb.bottom), (x, ab.top)])
        rel_rows.append(["REL", f"l43_{idx}", "Realization", port, adap, "", "", "", "", "", "", "", pts])

    # 4. Internal Domain Inheritance Buses inside `domain` package!
    dom_router = vp.OrthogonalRouter(cls_boxes, [], [])
    for pkey, children, side in DOMAIN_INTERNAL_INHERITANCE:
        bus = dom_router.route_tree_bus(pkey, children, parent_side=side, bus_offset=28)
        for ck, pts in bus.items():
            rel_rows.append(["REL", f"dgen_{pkey}_{ck}", "Generalization", pkey, ck, "", "", "", "", "", "", "", vp.format_points(pts)])

    # 5. Clean Outer-Margin Package-Level Architectural Dependencies (ZERO overlap with any class box!)
    left_x1 = outer_margin_x - 48
    left_x2 = outer_margin_x - 96
    right_x1 = outer_margin_x + full_pkg_w + 48
    right_x2 = outer_margin_x + full_pkg_w + 96

    p1, p2, p3, p4 = pkg_boxes["pkg_l1"], pkg_boxes["pkg_l2"], pkg_boxes["pkg_l3"], pkg_boxes["pkg_l4"]
    pdto, pdom = pkg_boxes["pkg_dto"], pkg_boxes["pkg_domain"]

    # Left margin: L1 -> application.dto (<<use>>), L2 -> application.dto (<<create>>)
    rel_rows.append(["REL", "p_l1_dto", "Dependency", "pkg_l1", "pkg_dto", "", "", "", "", "", "", "use",
                     vp.format_points([(p1.left, p1.cy), (left_x2, p1.cy), (left_x2, pdto.y + int(pdto.h * 0.35)), (pdto.left, pdto.y + int(pdto.h * 0.35))])])
    rel_rows.append(["REL", "p_l2_dto", "Dependency", "pkg_l2", "pkg_dto", "", "", "", "", "", "", "create",
                     vp.format_points([(p2.left, p2.cy), (left_x1, p2.cy), (left_x1, pdto.y + int(pdto.h * 0.65)), (pdto.left, pdto.y + int(pdto.h * 0.65))])])

    # Right margin: L2 -> domain (<<use>>), L3 -> domain (<<use>>), L4 -> domain (<<persist>>)
    rel_rows.append(["REL", "p_l2_dom", "Dependency", "pkg_l2", "pkg_domain", "", "", "", "", "", "", "use",
                     vp.format_points([(p2.right, p2.cy), (right_x2, p2.cy), (right_x2, pdom.y + int(pdom.h * 0.28)), (pdom.right, pdom.y + int(pdom.h * 0.28))])])
    rel_rows.append(["REL", "p_l3_dom", "Dependency", "pkg_l3", "pkg_domain", "", "", "", "", "", "", "use",
                     vp.format_points([(p3.right, p3.cy), (right_x1, p3.cy), (right_x1, pdom.y + int(pdom.h * 0.52)), (pdom.right, pdom.y + int(pdom.h * 0.52))])])
    rel_rows.append(["REL", "p_l4_dom", "Dependency", "pkg_l4", "pkg_domain", "", "", "", "", "", "", "persist",
                     vp.format_points([(p4.right, p4.cy), (right_x1 - 22, p4.cy), (right_x1 - 22, pdom.y + int(pdom.h * 0.76)), (pdom.right, pdom.y + int(pdom.h * 0.76))])])

    # Assemble final BUILD_CLASS payload
    rows: List[List[object]] = [
        ["BUILD_CLASS", EXPORT_BASE, DIAGRAM_TITLE, MODEL_PKG, str(vp.V6_VPP), "0", "1"]
    ]
    # Packages first
    for pk in ("pkg_l1", "pkg_l2", "pkg_l3", "pkg_l4", "pkg_dto", "pkg_domain"):
        pb = pkg_boxes[pk]
        rows.append(["PKG", pk, pkg_titles[pk], pb.x, pb.y, pb.w, pb.h, PKG_COLORS[pk], "", "layer"])

    # L1..L4 Classes
    for llist in layer_lists:
        for k, name, pkg, col, is_abs, stereos, attrs, ops in llist:
            b = cls_boxes[k]
            rows.append(["CLS", k, name, b.x, b.y, b.w, b.h, pkg, "1" if is_abs else "0", ",".join(stereos), CLS_COLORS[pkg], "0"])
            for vis, an, at in attrs:
                rows.append(["ATTR", k, vis, an, at, "", "0", "0"])
            for vis, on, ret, params in ops:
                rows.append(["OP", k, vis, on, ret, params, "1" if is_abs else "0", "0"])

    # L5a DTOs
    for k, name, attrs in L5_DTOS:
        b = cls_boxes[k]
        rows.append(["CLS", k, name, b.x, b.y, b.w, b.h, "pkg_dto", "0", "DTO", CLS_COLORS["pkg_dto"], "0"])
        for vis, an, at in attrs:
            rows.append(["ATTR", k, vis, an, at, "", "0", "0"])

    # L5b Compact Domain Entities (names + stereotypes only, zero clutter!)
    for row_items in DOMAIN_GRID:
        for k, name, is_abs, stereo in row_items:
            b = cls_boxes[k]
            rows.append(["CLS", k, name, b.x, b.y, b.w, b.h, "pkg_domain", "1" if is_abs else "0", stereo, CLS_COLORS["pkg_domain"], "1"])

    rows.extend(rel_rows)

    print(f"Pass 2: Rendering {len(cls_boxes)} classes across 6 layer packages & {len(rel_rows)} connectors...", flush=True)
    print(" ", vp.send_vp_job(rows), flush=True)


if __name__ == "__main__":
    main()
