"""
Single Source of Truth — Atelier Fashion E-Commerce Enterprise Domain Specification.
Ensures 100% consistency across:
  1. Unified Analysis Class Diagram
  2. Unified Design Class Diagram
  3. Unified Data Model (ERD) — Physical 3NF Orange VP ERD
  4. Unified Layered Architecture Diagram (5-Layer Clean/Hexagonal)
"""

# ---------------------------------------------------------------------------
# SHARED ENUMERATIONS (used in Analysis & Design)
# ---------------------------------------------------------------------------
ENUMS = {
    "OrderStatus": [
        "PendingPayment", "Confirmed", "Packing", "Shipped",
        "Delivered", "Cancelled", "Expired", "DeliveryFailed",
    ],
    "PaymentStatus": [
        "Pending", "Processing", "Succeeded", "Failed", "Cancelled", "Refunded",
    ],
    "ReturnStatus": [
        "Requested", "Approved", "Received", "Inspected",
        "AwaitingChoice", "Resolved", "Rejected", "Withdrawn",
    ],
    "ShipmentStatus": [
        "Registered", "InTransit", "Delivered", "DeliveryFailed", "ReturnedToSender",
    ],
    "StaffRole": [
        "Merchandiser", "Warehouse", "CustomerService", "Finance", "Manager", "Admin",
    ],
    "LoyaltyTier": [
        "Member", "Silver", "Gold", "AtelierPrive",
    ],
}

# ---------------------------------------------------------------------------
# CORE DOMAIN CLASSES (Analysis + Design)
# Each entry:
#   key, name, abstract, orm, color_group
#   analysis_attrs: list[(vis, name)]          -- conceptual (no FK, no SQL types)
#   analysis_ops:   list[(vis, name)]          -- conceptual business responsibilities
#   design_attrs:   list[(vis, name, type)]    -- full typed attributes with PK id
#   design_ops:     list[(vis, name, ret, params, abstract)]
# ---------------------------------------------------------------------------
DOMAIN_CLASSES = [
    # --- ZONE A: Identity, Access, CRM & Loyalty ---
    {
        "key": "Account", "name": "Account", "abstract": True, "orm": True, "zone": "identity",
        "analysis_attrs": [("-", "email"), ("-", "passwordHash"), ("-", "active"), ("-", "mfaEnabled"), ("-", "createdAt")],
        "analysis_ops": [("+", "authenticate"), ("+", "lock"), ("+", "verifyMfa")],
        "design_attrs": [("-", "accountId", "long"), ("-", "email", "String"), ("-", "passwordHash", "String"), ("-", "active", "boolean"), ("-", "mfaEnabled", "boolean"), ("-", "totpSecret", "String"), ("-", "createdAt", "Timestamp")],
        "design_ops": [("+", "authenticate", "boolean", "rawPassword:String", False), ("+", "verifyMfa", "boolean", "totpCode:String", False), ("+", "lock", "void", "reason:String", False), ("+", "displayName", "String", "", True)],
    },
    {
        "key": "Customer", "name": "Customer", "abstract": False, "orm": True, "zone": "identity",
        "analysis_attrs": [("-", "fullName"), ("-", "phone"), ("-", "cartRevision"), ("-", "preferredFit")],
        "analysis_ops": [("+", "canPlaceOrder"), ("+", "defaultAddress")],
        "design_attrs": [("-", "fullName", "String"), ("-", "phone", "String"), ("-", "cartRevision", "int"), ("-", "preferredFit", "String")],
        "design_ops": [("+", "canPlaceOrder", "boolean", "", False), ("+", "defaultAddress", "Address", "", False), ("+", "displayName", "String", "", False)],
    },
    {
        "key": "StaffMember", "name": "StaffMember", "abstract": False, "orm": True, "zone": "identity",
        "analysis_attrs": [("-", "employeeCode"), ("-", "department"), ("-", "role")],
        "analysis_ops": [("+", "hasPermission")],
        "design_attrs": [("-", "employeeCode", "String"), ("-", "department", "String"), ("-", "role", "StaffRole")],
        "design_ops": [("+", "hasPermission", "boolean", "action:String", False), ("+", "displayName", "String", "", False)],
    },
    {
        "key": "Administrator", "name": "Administrator", "abstract": False, "orm": True, "zone": "identity",
        "analysis_attrs": [("-", "adminLevel"), ("-", "clearanceScope")],
        "analysis_ops": [("+", "provisionStaff"), ("+", "revokeSession")],
        "design_attrs": [("-", "adminLevel", "int"), ("-", "clearanceScope", "String")],
        "design_ops": [("+", "provisionStaff", "StaffMember", "email:String;role:StaffRole", False), ("+", "revokeSession", "void", "sessionId:long", False), ("+", "displayName", "String", "", False)],
    },
    {
        "key": "Address", "name": "Address", "abstract": False, "orm": True, "zone": "identity",
        "analysis_attrs": [("-", "recipientName"), ("-", "phone"), ("-", "streetLine"), ("-", "ward"), ("-", "city"), ("-", "isDefault")],
        "analysis_ops": [("+", "formatLabel")],
        "design_attrs": [("-", "addressId", "long"), ("-", "recipientName", "String"), ("-", "phone", "String"), ("-", "streetLine", "String"), ("-", "ward", "String"), ("-", "city", "String"), ("-", "isDefault", "boolean")],
        "design_ops": [("+", "toSnapshot", "AddressSnapshot", "", False), ("+", "markDefault", "void", "", False)],
    },
    {
        "key": "BodyProfile", "name": "BodyProfile", "abstract": False, "orm": True, "zone": "identity",
        "analysis_attrs": [("-", "heightCm"), ("-", "weightKg"), ("-", "chestCm"), ("-", "waistCm"), ("-", "hipCm"), ("-", "fitPreference")],
        "analysis_ops": [("+", "suggestSize")],
        "design_attrs": [("-", "profileId", "long"), ("-", "heightCm", "int"), ("-", "weightKg", "Decimal"), ("-", "chestCm", "int"), ("-", "waistCm", "int"), ("-", "hipCm", "int"), ("-", "fitPreference", "String")],
        "design_ops": [("+", "suggestSize", "String", "chart:SizeChart", False)],
    },
    {
        "key": "LoyaltyAccount", "name": "LoyaltyAccount", "abstract": False, "orm": True, "zone": "identity",
        "analysis_attrs": [("-", "tier"), ("-", "pointsBalance"), ("-", "lifetimeSpend")],
        "analysis_ops": [("+", "earnPoints"), ("+", "redeemPoints")],
        "design_attrs": [("-", "loyaltyId", "long"), ("-", "tier", "LoyaltyTier"), ("-", "pointsBalance", "int"), ("-", "lifetimeSpend", "Money")],
        "design_ops": [("+", "earnPoints", "LoyaltyTransaction", "orderTotal:Money;ref:String", False), ("+", "redeemPoints", "Money", "points:int", False), ("+", "evaluateTier", "LoyaltyTier", "", False)],
    },
    {
        "key": "LoyaltyTransaction", "name": "LoyaltyTransaction", "abstract": False, "orm": True, "zone": "identity",
        "analysis_attrs": [("-", "pointsDelta"), ("-", "kind"), ("-", "referenceCode"), ("-", "occurredAt")],
        "analysis_ops": [],
        "design_attrs": [("-", "txId", "long"), ("-", "pointsDelta", "int"), ("-", "kind", "String"), ("-", "referenceCode", "String"), ("-", "occurredAt", "Timestamp")],
        "design_ops": [("+", "isCredit", "boolean", "", False)],
    },
    {
        "key": "Wishlist", "name": "Wishlist", "abstract": False, "orm": True, "zone": "identity",
        "analysis_attrs": [("-", "title"), ("-", "updatedAt")],
        "analysis_ops": [("+", "addVariant"), ("+", "removeVariant")],
        "design_attrs": [("-", "wishlistId", "long"), ("-", "title", "String"), ("-", "updatedAt", "Timestamp")],
        "design_ops": [("+", "addVariant", "void", "sku:String", False), ("+", "removeVariant", "void", "sku:String", False)],
    },

    # --- ZONE B: Catalogue, Merchandising & Sizing ---
    {
        "key": "Category", "name": "Category", "abstract": False, "orm": True, "zone": "catalogue",
        "analysis_attrs": [("-", "slug"), ("-", "name"), ("-", "displayOrder")],
        "analysis_ops": [("+", "isRoot")],
        "design_attrs": [("-", "categoryId", "long"), ("-", "slug", "String"), ("-", "name", "String"), ("-", "displayOrder", "int")],
        "design_ops": [("+", "isRoot", "boolean", "", False), ("+", "fullPath", "String", "", False)],
    },
    {
        "key": "Collection", "name": "Collection", "abstract": False, "orm": True, "zone": "catalogue",
        "analysis_attrs": [("-", "code"), ("-", "name"), ("-", "season"), ("-", "launchDate"), ("-", "active")],
        "analysis_ops": [("+", "isCurrentSeason")],
        "design_attrs": [("-", "collectionId", "long"), ("-", "code", "String"), ("-", "name", "String"), ("-", "season", "String"), ("-", "launchDate", "Timestamp"), ("-", "active", "boolean")],
        "design_ops": [("+", "isCurrentSeason", "boolean", "now:Timestamp", False)],
    },
    {
        "key": "Lookbook", "name": "Lookbook", "abstract": False, "orm": True, "zone": "catalogue",
        "analysis_attrs": [("-", "title"), ("-", "editorialNote"), ("-", "coverImageUrl"), ("-", "published")],
        "analysis_ops": [("+", "shopTheLook")],
        "design_attrs": [("-", "lookbookId", "long"), ("-", "title", "String"), ("-", "editorialNote", "String"), ("-", "coverImageUrl", "String"), ("-", "published", "boolean")],
        "design_ops": [("+", "availableVariants", "List<ProductVariant>", "", False)],
    },
    {
        "key": "Product", "name": "Product", "abstract": True, "orm": True, "zone": "catalogue",
        "analysis_attrs": [("-", "slug"), ("-", "title"), ("-", "description"), ("-", "material"), ("-", "careGuide"), ("-", "published"), ("-", "revision")],
        "analysis_ops": [("+", "isSearchable"), ("+", "specifications")],
        "design_attrs": [("-", "productId", "long"), ("-", "slug", "String"), ("-", "title", "String"), ("-", "description", "String"), ("-", "material", "String"), ("-", "careGuide", "String"), ("-", "published", "boolean"), ("-", "revision", "int")],
        "design_ops": [("+", "isSearchable", "boolean", "", False), ("+", "specifications", "Map<String,String>", "", True), ("+", "searchDocument", "String", "", False)],
    },
    {
        "key": "ApparelGarment", "name": "ApparelGarment", "abstract": False, "orm": True, "zone": "catalogue",
        "analysis_attrs": [("-", "silhouette"), ("-", "fitType"), ("-", "fabricGsm"), ("-", "neckline")],
        "analysis_ops": [("+", "specifications")],
        "design_attrs": [("-", "silhouette", "String"), ("-", "fitType", "String"), ("-", "fabricGsm", "int"), ("-", "neckline", "String")],
        "design_ops": [("+", "specifications", "Map<String,String>", "", False)],
    },
    {
        "key": "FootwearItem", "name": "FootwearItem", "abstract": False, "orm": True, "zone": "catalogue",
        "analysis_attrs": [("-", "heelHeightMm"), ("-", "soleMaterial"), ("-", "toeShape"), ("-", "widthFit")],
        "analysis_ops": [("+", "specifications")],
        "design_attrs": [("-", "heelHeightMm", "int"), ("-", "soleMaterial", "String"), ("-", "toeShape", "String"), ("-", "widthFit", "String")],
        "design_ops": [("+", "specifications", "Map<String,String>", "", False)],
    },
    {
        "key": "FashionAccessory", "name": "FashionAccessory", "abstract": False, "orm": True, "zone": "catalogue",
        "analysis_attrs": [("-", "dimensionsCm"), ("-", "hardwareFinish"), ("-", "claspType")],
        "analysis_ops": [("+", "specifications")],
        "design_attrs": [("-", "dimensionsCm", "String"), ("-", "hardwareFinish", "String"), ("-", "claspType", "String")],
        "design_ops": [("+", "specifications", "Map<String,String>", "", False)],
    },
    {
        "key": "ProductMedia", "name": "ProductMedia", "abstract": False, "orm": True, "zone": "catalogue",
        "analysis_attrs": [("-", "imageUrl"), ("-", "altText"), ("-", "colourTag"), ("-", "sortOrder"), ("-", "isPrimary")],
        "analysis_ops": [],
        "design_attrs": [("-", "mediaId", "long"), ("-", "imageUrl", "String"), ("-", "altText", "String"), ("-", "colourTag", "String"), ("-", "sortOrder", "int"), ("-", "isPrimary", "boolean")],
        "design_ops": [("+", "matchesColour", "boolean", "colour:String", False)],
    },
    {
        "key": "SizeChart", "name": "SizeChart", "abstract": False, "orm": True, "zone": "catalogue",
        "analysis_attrs": [("-", "name"), ("-", "regionStandard"), ("-", "version"), ("-", "active")],
        "analysis_ops": [("+", "matchMeasurement")],
        "design_attrs": [("-", "chartId", "long"), ("-", "name", "String"), ("-", "regionStandard", "String"), ("-", "version", "int"), ("-", "active", "boolean")],
        "design_ops": [("+", "matchMeasurement", "String", "chest:int;waist:int;hip:int", False)],
    },
    {
        "key": "SizeMeasurement", "name": "SizeMeasurement", "abstract": False, "orm": True, "zone": "catalogue",
        "analysis_attrs": [("-", "sizeLabel"), ("-", "chestCm"), ("-", "waistCm"), ("-", "hipCm"), ("-", "lengthCm")],
        "analysis_ops": [],
        "design_attrs": [("-", "measureId", "long"), ("-", "sizeLabel", "String"), ("-", "chestCm", "String"), ("-", "waistCm", "String"), ("-", "hipCm", "String"), ("-", "lengthCm", "String")],
        "design_ops": [("+", "fitsBody", "boolean", "profile:BodyProfile", False)],
    },
    {
        "key": "ProductVariant", "name": "ProductVariant", "abstract": False, "orm": True, "zone": "catalogue",
        "analysis_attrs": [("-", "sku"), ("-", "barcode"), ("-", "size"), ("-", "colour"), ("-", "unitPrice"), ("-", "compareAtPrice"), ("-", "active")],
        "analysis_ops": [("+", "isSellable"), ("+", "discountPercent")],
        "design_attrs": [("-", "sku", "String"), ("-", "barcode", "String"), ("-", "size", "String"), ("-", "colour", "String"), ("-", "unitPrice", "Money"), ("-", "compareAtPrice", "Money"), ("-", "active", "boolean")],
        "design_ops": [("+", "isSellable", "boolean", "", False), ("+", "discountPercent", "int", "", False)],
    },

    # --- ZONE C: Multi-Warehouse Inventory & Procurement ---
    {
        "key": "Warehouse", "name": "Warehouse", "abstract": False, "orm": True, "zone": "inventory",
        "analysis_attrs": [("-", "code"), ("-", "name"), ("-", "city"), ("-", "warehouseType"), ("-", "isPickupPoint")],
        "analysis_ops": [("+", "canFulfil")],
        "design_attrs": [("-", "warehouseId", "long"), ("-", "code", "String"), ("-", "name", "String"), ("-", "city", "String"), ("-", "warehouseType", "String"), ("-", "isPickupPoint", "boolean")],
        "design_ops": [("+", "canFulfil", "boolean", "sku:String;qty:int", False)],
    },
    {
        "key": "InventoryBalance", "name": "InventoryBalance", "abstract": False, "orm": True, "zone": "inventory",
        "analysis_attrs": [("-", "onHand"), ("-", "reserved"), ("-", "damaged"), ("-", "reorderPoint")],
        "analysis_ops": [("+", "available"), ("+", "reserve"), ("+", "release"), ("+", "consume")],
        "design_attrs": [("-", "onHand", "int"), ("-", "reserved", "int"), ("-", "damaged", "int"), ("-", "reorderPoint", "int")],
        "design_ops": [("+", "available", "int", "", False), ("+", "reserve", "void", "qty:int", False), ("+", "release", "void", "qty:int", False), ("+", "consume", "void", "qty:int", False), ("+", "needsRestock", "boolean", "", False)],
    },
    {
        "key": "StockReservation", "name": "StockReservation", "abstract": False, "orm": True, "zone": "inventory",
        "analysis_attrs": [("-", "quantity"), ("-", "kind"), ("-", "status"), ("-", "operationKey"), ("-", "expiresAt")],
        "analysis_ops": [("+", "isExpired"), ("+", "release")],
        "design_attrs": [("-", "reservationId", "long"), ("-", "quantity", "int"), ("-", "kind", "String"), ("-", "status", "String"), ("-", "operationKey", "String"), ("-", "expiresAt", "Timestamp")],
        "design_ops": [("+", "isExpired", "boolean", "now:Timestamp", False), ("+", "consume", "void", "", False), ("+", "release", "void", "", False)],
    },
    {
        "key": "StockMovement", "name": "StockMovement", "abstract": False, "orm": True, "zone": "inventory",
        "analysis_attrs": [("-", "quantityDelta"), ("-", "damagedDelta"), ("-", "movementType"), ("-", "referenceNo"), ("-", "reason"), ("-", "occurredAt")],
        "analysis_ops": [],
        "design_attrs": [("-", "movementId", "long"), ("-", "quantityDelta", "int"), ("-", "damagedDelta", "int"), ("-", "movementType", "String"), ("-", "referenceNo", "String"), ("-", "reason", "String"), ("-", "occurredAt", "Timestamp")],
        "design_ops": [("+", "isInbound", "boolean", "", False)],
    },
    {
        "key": "Supplier", "name": "Supplier", "abstract": False, "orm": True, "zone": "inventory",
        "analysis_attrs": [("-", "code"), ("-", "companyName"), ("-", "contactEmail"), ("-", "country"), ("-", "active")],
        "analysis_ops": [],
        "design_attrs": [("-", "supplierId", "long"), ("-", "code", "String"), ("-", "companyName", "String"), ("-", "contactEmail", "String"), ("-", "country", "String"), ("-", "active", "boolean")],
        "design_ops": [("+", "isActive", "boolean", "", False)],
    },
    {
        "key": "PurchaseOrder", "name": "PurchaseOrder", "abstract": False, "orm": True, "zone": "inventory",
        "analysis_attrs": [("-", "poNumber"), ("-", "status"), ("-", "expectedDate"), ("-", "totalCost")],
        "analysis_ops": [("+", "approve"), ("+", "receiveGoods")],
        "design_attrs": [("-", "poId", "long"), ("-", "poNumber", "String"), ("-", "status", "String"), ("-", "expectedDate", "Timestamp"), ("-", "totalCost", "Money")],
        "design_ops": [("+", "approve", "void", "approverId:long", False), ("+", "receiveGoods", "List<StockMovement>", "receiptRef:String", False)],
    },
    {
        "key": "PurchaseOrderLine", "name": "PurchaseOrderLine", "abstract": False, "orm": True, "zone": "inventory",
        "analysis_attrs": [("-", "orderedQty"), ("-", "receivedQty"), ("-", "unitCost")],
        "analysis_ops": [("+", "lineCost")],
        "design_attrs": [("-", "poLineId", "long"), ("-", "orderedQty", "int"), ("-", "receivedQty", "int"), ("-", "unitCost", "Money")],
        "design_ops": [("+", "lineCost", "Money", "", False), ("+", "remainingQty", "int", "", False)],
    },

    # --- ZONE D: Cart, Promotions & Order Core ---
    {
        "key": "Cart", "name": "Cart", "abstract": False, "orm": True, "zone": "order",
        "analysis_attrs": [("-", "revision"), ("-", "updatedAt")],
        "analysis_ops": [("+", "addLine"), ("+", "updateQty"), ("+", "subtotal")],
        "design_attrs": [("-", "cartId", "long"), ("-", "revision", "int"), ("-", "updatedAt", "Timestamp")],
        "design_ops": [("+", "addLine", "CartLine", "variant:ProductVariant;qty:int", False), ("+", "updateQty", "void", "sku:String;qty:int", False), ("+", "subtotal", "Money", "", False), ("+", "clear", "void", "", False)],
    },
    {
        "key": "CartLine", "name": "CartLine", "abstract": False, "orm": True, "zone": "order",
        "analysis_attrs": [("-", "quantity"), ("-", "addedAt")],
        "analysis_ops": [("+", "lineSubtotal")],
        "design_attrs": [("-", "cartLineId", "long"), ("-", "quantity", "int"), ("-", "addedAt", "Timestamp")],
        "design_ops": [("+", "lineSubtotal", "Money", "", False)],
    },
    {
        "key": "Voucher", "name": "Voucher", "abstract": False, "orm": True, "zone": "order",
        "analysis_attrs": [("-", "code"), ("-", "discountType"), ("-", "discountValue"), ("-", "minOrderTotal"), ("-", "maxDiscount"), ("-", "validFrom"), ("-", "validTo"), ("-", "usageLimit"), ("-", "usedCount")],
        "analysis_ops": [("+", "isEligible"), ("+", "computeDiscount")],
        "design_attrs": [("-", "voucherId", "long"), ("-", "code", "String"), ("-", "discountType", "String"), ("-", "discountValue", "Decimal"), ("-", "minOrderTotal", "Money"), ("-", "maxDiscount", "Money"), ("-", "validFrom", "Timestamp"), ("-", "validTo", "Timestamp"), ("-", "usageLimit", "int"), ("-", "usedCount", "int")],
        "design_ops": [("+", "isEligible", "boolean", "subtotal:Money;now:Timestamp", False), ("+", "computeDiscount", "Money", "subtotal:Money", False), ("+", "consume", "void", "", False)],
    },
    {
        "key": "VoucherRedemption", "name": "VoucherRedemption", "abstract": False, "orm": True, "zone": "order",
        "analysis_attrs": [("-", "redeemedAt"), ("-", "discountApplied"), ("-", "orderCode")],
        "analysis_ops": [],
        "design_attrs": [("-", "redemptionId", "long"), ("-", "redeemedAt", "Timestamp"), ("-", "discountApplied", "Money"), ("-", "orderCode", "String")],
        "design_ops": [],
    },
    {
        "key": "Order", "name": "Order", "abstract": False, "orm": True, "zone": "order",
        "analysis_attrs": [("-", "orderCode"), ("-", "requestKey"), ("-", "status"), ("-", "shippingFee"), ("-", "discountTotal"), ("-", "grandTotal"), ("-", "expiresAt"), ("-", "placedAt"), ("-", "deliveredAt"), ("-", "version")],
        "analysis_ops": [("+", "merchandiseTotal"), ("+", "canCancel"), ("+", "markPaid"), ("+", "expire")],
        "design_attrs": [("-", "orderId", "long"), ("-", "orderCode", "String"), ("-", "requestKey", "String"), ("-", "quoteFingerprint", "String"), ("-", "status", "OrderStatus"), ("-", "shippingFee", "Money"), ("-", "discountTotal", "Money"), ("-", "grandTotal", "Money"), ("-", "expiresAt", "Timestamp"), ("-", "placedAt", "Timestamp"), ("-", "deliveredAt", "Timestamp"), ("-", "version", "int")],
        "design_ops": [("+", "merchandiseTotal", "Money", "", False), ("+", "canCancel", "boolean", "", False), ("+", "markPaid", "void", "capturedAt:Timestamp", False), ("+", "cancel", "void", "reason:String", False), ("+", "expire", "void", "now:Timestamp", False)],
    },
    {
        "key": "OrderLine", "name": "OrderLine", "abstract": False, "orm": True, "zone": "order",
        "analysis_attrs": [("-", "quantity"), ("-", "unitPrice"), ("-", "lineDiscount"), ("-", "skuSnapshot"), ("-", "variantSnapshot")],
        "analysis_ops": [("+", "netTotal"), ("+", "unitNetForOrdinal")],
        "design_attrs": [("-", "orderLineId", "long"), ("-", "quantity", "int"), ("-", "unitPrice", "Money"), ("-", "lineDiscount", "Money"), ("-", "skuSnapshot", "String"), ("-", "variantSnapshot", "String")],
        "design_ops": [("+", "netTotal", "Money", "", False), ("+", "unitNetForOrdinal", "Money", "ordinal:int", False)],
    },
    {
        "key": "AddressSnapshot", "name": "AddressSnapshot", "abstract": False, "orm": True, "zone": "order",
        "analysis_attrs": [("-", "recipientName"), ("-", "phone"), ("-", "streetLine"), ("-", "city"), ("-", "postalCode")],
        "analysis_ops": [],
        "design_attrs": [("-", "snapshotId", "long"), ("-", "recipientName", "String"), ("-", "phone", "String"), ("-", "streetLine", "String"), ("-", "city", "String"), ("-", "postalCode", "String")],
        "design_ops": [("+", "formatted", "String", "", False)],
    },

    # --- ZONE E: Payments, Fulfilment & After-Sales Reverse Logistics ---
    {
        "key": "Payment", "name": "Payment", "abstract": True, "orm": True, "zone": "payment",
        "analysis_attrs": [("-", "operationKey"), ("-", "providerRef"), ("-", "amount"), ("-", "status"), ("-", "capturedAt")],
        "analysis_ops": [("+", "markSucceeded"), ("+", "markFailed"), ("+", "refundableBalance")],
        "design_attrs": [("-", "paymentId", "long"), ("-", "operationKey", "String"), ("-", "providerRef", "String"), ("-", "amount", "Money"), ("-", "status", "PaymentStatus"), ("-", "capturedAt", "Timestamp"), ("-", "errorDetail", "String")],
        "design_ops": [("+", "markSucceeded", "void", "ref:String;at:Timestamp", False), ("+", "markFailed", "void", "error:String", False), ("+", "refundableBalance", "Money", "", False), ("+", "paymentChannel", "String", "", True)],
    },
    {
        "key": "CardPayment", "name": "CardPayment", "abstract": False, "orm": True, "zone": "payment",
        "analysis_attrs": [("-", "cardBrand"), ("-", "lastFourDigits"), ("-", "hostedCheckoutUrl")],
        "analysis_ops": [],
        "design_attrs": [("-", "cardBrand", "String"), ("-", "lastFourDigits", "String"), ("-", "hostedCheckoutUrl", "String")],
        "design_ops": [("+", "paymentChannel", "String", "", False)],
    },
    {
        "key": "EWalletPayment", "name": "EWalletPayment", "abstract": False, "orm": True, "zone": "payment",
        "analysis_attrs": [("-", "walletProvider"), ("-", "walletPhone"), ("-", "deepLinkUrl")],
        "analysis_ops": [],
        "design_attrs": [("-", "walletProvider", "String"), ("-", "walletPhone", "String"), ("-", "deepLinkUrl", "String")],
        "design_ops": [("+", "paymentChannel", "String", "", False)],
    },
    {
        "key": "BankTransferPayment", "name": "BankTransferPayment", "abstract": False, "orm": True, "zone": "payment",
        "analysis_attrs": [("-", "bankCode"), ("-", "vietQrRef"), ("-", "transferNote")],
        "analysis_ops": [],
        "design_attrs": [("-", "bankCode", "String"), ("-", "vietQrRef", "String"), ("-", "transferNote", "String")],
        "design_ops": [("+", "paymentChannel", "String", "", False)],
    },
    {
        "key": "CashOnDelivery", "name": "CashOnDelivery", "abstract": False, "orm": True, "zone": "payment",
        "analysis_attrs": [("-", "collectorName"), ("-", "receiptNumber"), ("-", "collectedAt")],
        "analysis_ops": [("+", "confirmCollection")],
        "design_attrs": [("-", "collectorName", "String"), ("-", "receiptNumber", "String"), ("-", "collectedAt", "Timestamp")],
        "design_ops": [("+", "confirmCollection", "void", "receipt:String;at:Timestamp", False), ("+", "paymentChannel", "String", "", False)],
    },
    {
        "key": "Carrier", "name": "Carrier", "abstract": False, "orm": True, "zone": "fulfilment",
        "analysis_attrs": [("-", "code"), ("-", "name"), ("-", "serviceLevel"), ("-", "trackingUrlTemplate")],
        "analysis_ops": [],
        "design_attrs": [("-", "carrierId", "long"), ("-", "code", "String"), ("-", "name", "String"), ("-", "serviceLevel", "String"), ("-", "trackingUrlTemplate", "String")],
        "design_ops": [("+", "buildTrackingUrl", "String", "trackingRef:String", False)],
    },
    {
        "key": "Shipment", "name": "Shipment", "abstract": False, "orm": True, "zone": "fulfilment",
        "analysis_attrs": [("-", "trackingRef"), ("-", "status"), ("-", "shippingFee"), ("-", "dispatchedAt"), ("-", "deliveredAt")],
        "analysis_ops": [("+", "recordEvent"), ("+", "isDelivered")],
        "design_attrs": [("-", "shipmentId", "long"), ("-", "trackingRef", "String"), ("-", "status", "ShipmentStatus"), ("-", "shippingFee", "Money"), ("-", "dispatchedAt", "Timestamp"), ("-", "deliveredAt", "Timestamp")],
        "design_ops": [("+", "recordEvent", "TrackingEvent", "eventId:String;status:ShipmentStatus", False), ("+", "isDelivered", "boolean", "", False)],
    },
    {
        "key": "TrackingEvent", "name": "TrackingEvent", "abstract": False, "orm": True, "zone": "fulfilment",
        "analysis_attrs": [("-", "eventId"), ("-", "status"), ("-", "location"), ("-", "occurredAt")],
        "analysis_ops": [],
        "design_attrs": [("-", "trackingEventId", "long"), ("-", "eventId", "String"), ("-", "status", "ShipmentStatus"), ("-", "location", "String"), ("-", "occurredAt", "Timestamp")],
        "design_ops": [],
    },
    {
        "key": "ReturnRequest", "name": "ReturnRequest", "abstract": False, "orm": True, "zone": "aftersales",
        "analysis_attrs": [("-", "requestKey"), ("-", "status"), ("-", "reasonCode"), ("-", "reasonDetail"), ("-", "requestedAt"), ("-", "decisionNote")],
        "analysis_ops": [("+", "approve"), ("+", "reject"), ("+", "withdraw")],
        "design_attrs": [("-", "returnId", "long"), ("-", "requestKey", "String"), ("-", "status", "ReturnStatus"), ("-", "reasonCode", "String"), ("-", "reasonDetail", "String"), ("-", "requestedAt", "Timestamp"), ("-", "decisionNote", "String")],
        "design_ops": [("+", "approve", "void", "staffId:long;note:String", False), ("+", "reject", "void", "reason:String", False), ("+", "withdraw", "void", "", False)],
    },
    {
        "key": "ReturnLine", "name": "ReturnLine", "abstract": False, "orm": True, "zone": "aftersales",
        "analysis_attrs": [("-", "quantity"), ("-", "receivedQty"), ("-", "acceptedQty"), ("-", "saleableQty"), ("-", "unitOrdinals")],
        "analysis_ops": [("+", "validateCounts")],
        "design_attrs": [("-", "returnLineId", "long"), ("-", "quantity", "int"), ("-", "receivedQty", "int"), ("-", "acceptedQty", "int"), ("-", "saleableQty", "int"), ("-", "unitOrdinals", "String")],
        "design_ops": [("+", "validateCounts", "boolean", "", False), ("+", "applyInspection", "void", "insp:Inspection", False)],
    },
    {
        "key": "Inspection", "name": "Inspection", "abstract": False, "orm": True, "zone": "aftersales",
        "analysis_attrs": [("-", "receiptRef"), ("-", "receivedQty"), ("-", "acceptedQty"), ("-", "saleableQty"), ("-", "conditionNotes"), ("-", "inspectedAt")],
        "analysis_ops": [],
        "design_attrs": [("-", "inspectionId", "long"), ("-", "receiptRef", "String"), ("-", "receivedQty", "int"), ("-", "acceptedQty", "int"), ("-", "saleableQty", "int"), ("-", "conditionNotes", "String"), ("-", "inspectedAt", "Timestamp")],
        "design_ops": [("+", "damagedQty", "int", "", False)],
    },
    {
        "key": "ReturnRemedy", "name": "ReturnRemedy", "abstract": True, "orm": True, "zone": "aftersales",
        "analysis_attrs": [("-", "operationKey"), ("-", "status"), ("-", "issuedAt")],
        "analysis_ops": [("+", "execute")],
        "design_attrs": [("-", "remedyId", "long"), ("-", "operationKey", "String"), ("-", "status", "String"), ("-", "issuedAt", "Timestamp")],
        "design_ops": [("+", "execute", "void", "", True), ("+", "isCompleted", "boolean", "", False)],
    },
    {
        "key": "RefundRemedy", "name": "RefundRemedy", "abstract": False, "orm": True, "zone": "aftersales",
        "analysis_attrs": [("-", "providerRef"), ("-", "amount"), ("-", "completedAt")],
        "analysis_ops": [("+", "execute"), ("+", "allocateUnits")],
        "design_attrs": [("-", "providerRef", "String"), ("-", "amount", "Money"), ("-", "completedAt", "Timestamp")],
        "design_ops": [("+", "execute", "void", "", False), ("+", "allocateUnits", "List<RefundAllocation>", "line:OrderLine", False)],
    },
    {
        "key": "ExchangeRemedy", "name": "ExchangeRemedy", "abstract": False, "orm": True, "zone": "aftersales",
        "analysis_attrs": [("-", "quantity"), ("-", "trackingRef"), ("-", "exchangeStatus")],
        "analysis_ops": [("+", "execute"), ("+", "allocateReplacement")],
        "design_attrs": [("-", "quantity", "int"), ("-", "trackingRef", "String"), ("-", "exchangeStatus", "String")],
        "design_ops": [("+", "execute", "void", "", False), ("+", "allocateReplacement", "StockReservation", "sku:String", False)],
    },
    {
        "key": "StoreCreditRemedy", "name": "StoreCreditRemedy", "abstract": False, "orm": True, "zone": "aftersales",
        "analysis_attrs": [("-", "creditCode"), ("-", "balanceAmount"), ("-", "expiresAt")],
        "analysis_ops": [("+", "execute"), ("+", "applyToOrder")],
        "design_attrs": [("-", "creditCode", "String"), ("-", "balanceAmount", "Money"), ("-", "expiresAt", "Timestamp")],
        "design_ops": [("+", "execute", "void", "", False), ("+", "applyToOrder", "Money", "orderTotal:Money", False)],
    },
    {
        "key": "RefundAllocation", "name": "RefundAllocation", "abstract": False, "orm": True, "zone": "aftersales",
        "analysis_attrs": [("-", "unitOrdinal"), ("-", "allocatedAmount")],
        "analysis_ops": [],
        "design_attrs": [("-", "allocationId", "long"), ("-", "unitOrdinal", "int"), ("-", "allocatedAmount", "Money")],
        "design_ops": [],
    },

    # --- ZONE F: Engagement, Support & AI Advisory ---
    {
        "key": "Review", "name": "Review", "abstract": False, "orm": True, "zone": "engagement",
        "analysis_attrs": [("-", "rating"), ("-", "fitRating"), ("-", "comment"), ("-", "published"), ("-", "createdAt")],
        "analysis_ops": [("+", "approve"), ("+", "hide")],
        "design_attrs": [("-", "reviewId", "long"), ("-", "rating", "int"), ("-", "fitRating", "String"), ("-", "comment", "String"), ("-", "published", "boolean"), ("-", "createdAt", "Timestamp")],
        "design_ops": [("+", "isValidRating", "boolean", "", False), ("+", "moderate", "void", "publish:boolean", False)],
    },
    {
        "key": "Notification", "name": "Notification", "abstract": False, "orm": True, "zone": "engagement",
        "analysis_attrs": [("-", "channel"), ("-", "title"), ("-", "message"), ("-", "isRead"), ("-", "sentAt")],
        "analysis_ops": [("+", "markRead")],
        "design_attrs": [("-", "notificationId", "long"), ("-", "operationKey", "String"), ("-", "channel", "String"), ("-", "title", "String"), ("-", "message", "String"), ("-", "isRead", "boolean"), ("-", "sentAt", "Timestamp")],
        "design_ops": [("+", "markRead", "void", "", False)],
    },
    {
        "key": "SupportTicket", "name": "SupportTicket", "abstract": False, "orm": True, "zone": "engagement",
        "analysis_attrs": [("-", "ticketCode"), ("-", "category"), ("-", "priority"), ("-", "status"), ("-", "subject"), ("-", "createdAt")],
        "analysis_ops": [("+", "assign"), ("+", "escalate"), ("+", "resolve")],
        "design_attrs": [("-", "ticketId", "long"), ("-", "ticketCode", "String"), ("-", "category", "String"), ("-", "priority", "String"), ("-", "status", "String"), ("-", "subject", "String"), ("-", "createdAt", "Timestamp"), ("-", "resolvedAt", "Timestamp")],
        "design_ops": [("+", "assign", "void", "staffId:long", False), ("+", "escalate", "void", "reason:String", False), ("+", "resolve", "void", "note:String", False)],
    },
    {
        "key": "PolicyDocument", "name": "PolicyDocument", "abstract": False, "orm": True, "zone": "ai",
        "analysis_attrs": [("-", "title"), ("-", "sectionCode"), ("-", "content"), ("-", "version"), ("-", "approved")],
        "analysis_ops": [("+", "isActivePolicy")],
        "design_attrs": [("-", "policyId", "long"), ("-", "title", "String"), ("-", "sectionCode", "String"), ("-", "content", "String"), ("-", "version", "int"), ("-", "approved", "boolean")],
        "design_ops": [("+", "isActivePolicy", "boolean", "", False)],
    },
    {
        "key": "AdviceSession", "name": "AdviceSession", "abstract": False, "orm": True, "zone": "ai",
        "analysis_attrs": [("-", "queryText"), ("-", "intentType"), ("-", "groundedAnswer"), ("-", "handedOff"), ("-", "createdAt")],
        "analysis_ops": [("+", "handoffToAgent")],
        "design_attrs": [("-", "adviceId", "long"), ("-", "queryText", "String"), ("-", "intentType", "String"), ("-", "groundedAnswer", "String"), ("-", "handedOff", "boolean"), ("-", "createdAt", "Timestamp")],
        "design_ops": [("+", "handoffToAgent", "SupportTicket", "", False)],
    },
    {
        "key": "SearchIndex", "name": "SearchIndex", "abstract": False, "orm": True, "zone": "ai",
        "analysis_attrs": [("-", "corpusHash"), ("-", "embeddingModel"), ("-", "status"), ("-", "builtAt")],
        "analysis_ops": [("+", "isReady")],
        "design_attrs": [("-", "indexId", "long"), ("-", "corpusHash", "String"), ("-", "embeddingModel", "String"), ("-", "status", "String"), ("-", "builtAt", "Timestamp")],
        "design_ops": [("+", "isReady", "boolean", "", False)],
    },
    {
        "key": "AIFeedback", "name": "AIFeedback", "abstract": False, "orm": True, "zone": "ai",
        "analysis_attrs": [("-", "feature"), ("-", "helpful"), ("-", "comment"), ("-", "createdAt")],
        "analysis_ops": [],
        "design_attrs": [("-", "feedbackId", "long"), ("-", "feature", "String"), ("-", "helpful", "boolean"), ("-", "comment", "String"), ("-", "createdAt", "Timestamp")],
        "design_ops": [],
    },
]

# ---------------------------------------------------------------------------
# DESIGN-ONLY TECHNICAL ENTITIES, VALUE OBJECTS & PATTERN INTERFACES
# ---------------------------------------------------------------------------
DESIGN_EXTRA_CLASSES = [
    # Technical ORM Entities (persisted in ERD!)
    {
        "key": "SessionToken", "name": "SessionToken", "abstract": False, "stereos": ["ORM Persistable"], "zone": "tech",
        "attrs": [("-", "sessionId", "long"), ("-", "tokenHash", "String"), ("-", "csrfToken", "String"), ("-", "mfaVerified", "boolean"), ("-", "expiresAt", "Timestamp")],
        "ops": [("+", "isValid", "boolean", "now:Timestamp", False), ("+", "revoke", "void", "", False)],
    },
    {
        "key": "AuditEvent", "name": "AuditEvent", "abstract": False, "stereos": ["ORM Persistable"], "zone": "tech",
        "attrs": [("-", "auditId", "long"), ("-", "action", "String"), ("-", "entityType", "String"), ("-", "referenceId", "String"), ("-", "correlationId", "String"), ("-", "detailJson", "String"), ("-", "occurredAt", "Timestamp")],
        "ops": [("+", "record", "AuditEvent", "actorId:long;action:String", False)],
    },
    {
        "key": "OutboxCommand", "name": "OutboxCommand", "abstract": False, "stereos": ["ORM Persistable"], "zone": "tech",
        "attrs": [("-", "outboxId", "long"), ("-", "operationKey", "String"), ("-", "commandKind", "String"), ("-", "payloadJson", "String"), ("-", "status", "String"), ("-", "attempts", "int"), ("-", "nextRetryAt", "Timestamp")],
        "ops": [("+", "claim", "boolean", "now:Timestamp", False), ("+", "markDone", "void", "", False), ("+", "scheduleRetry", "void", "error:String", False)],
    },
    {
        "key": "InboxEvent", "name": "InboxEvent", "abstract": False, "stereos": ["ORM Persistable"], "zone": "tech",
        "attrs": [("-", "inboxId", "long"), ("-", "provider", "String"), ("-", "eventId", "String"), ("-", "payloadJson", "String"), ("-", "status", "String"), ("-", "attempts", "int")],
        "ops": [("+", "markProcessed", "void", "", False), ("+", "scheduleRetry", "void", "error:String", False)],
    },
    {
        "key": "ProductEmbedding", "name": "ProductEmbedding", "abstract": False, "stereos": ["ORM Persistable"], "zone": "tech",
        "attrs": [("-", "embeddingId", "long"), ("-", "vectorData", "String"), ("-", "dimensions", "int"), ("-", "updatedAt", "Timestamp")],
        "ops": [("+", "cosineSimilarity", "double", "queryVec:float[]", False)],
    },
    {
        "key": "EvaluationRun", "name": "EvaluationRun", "abstract": False, "stereos": ["ORM Persistable"], "zone": "tech",
        "attrs": [("-", "runId", "long"), ("-", "metricName", "String"), ("-", "recallAtK", "double"), ("-", "mrrScore", "double"), ("-", "executedAt", "Timestamp")],
        "ops": [("+", "passedGate", "boolean", "minRecall:double", False)],
    },
    # Value Object
    {
        "key": "Money", "name": "Money", "abstract": False, "stereos": ["valueObject"], "zone": "vo",
        "attrs": [("-", "amountVnd", "long"), ("-", "currency", "String")],
        "ops": [("+", "add", "Money", "other:Money", False), ("+", "subtract", "Money", "other:Money", False), ("+", "multiply", "Money", "qty:int", False)],
    },
    # Design Pattern Interfaces + Concrete Implementations (Realization!)
    {
        "key": "IPaymentGateway", "name": "IPaymentGateway", "abstract": True, "stereos": ["interface"], "zone": "pattern",
        "attrs": [],
        "ops": [("+", "createSession", "String", "payment:Payment;order:Order", True), ("+", "executeRefund", "String", "refund:RefundRemedy", True), ("+", "verifyWebhook", "boolean", "raw:String;sig:String", True)],
    },
    {
        "key": "StripePaymentAdapter", "name": "StripePaymentAdapter", "abstract": False, "stereos": ["adapter"], "zone": "pattern",
        "attrs": [("-", "apiKey", "String"), ("-", "webhookSecret", "String")],
        "ops": [("+", "createSession", "String", "payment:Payment;order:Order", False), ("+", "executeRefund", "String", "refund:RefundRemedy", False), ("+", "verifyWebhook", "boolean", "raw:String;sig:String", False)],
    },
    {
        "key": "VnPayGatewayAdapter", "name": "VnPayGatewayAdapter", "abstract": False, "stereos": ["adapter"], "zone": "pattern",
        "attrs": [("-", "tmnCode", "String"), ("-", "hashSecret", "String")],
        "ops": [("+", "createSession", "String", "payment:Payment;order:Order", False), ("+", "executeRefund", "String", "refund:RefundRemedy", False), ("+", "verifyWebhook", "boolean", "raw:String;sig:String", False)],
    },
    {
        "key": "ICarrierGateway", "name": "ICarrierGateway", "abstract": True, "stereos": ["interface"], "zone": "pattern",
        "attrs": [],
        "ops": [("+", "registerShipment", "String", "order:Order;opKey:String", True), ("+", "verifyCallback", "boolean", "raw:String;sig:String", True)],
    },
    {
        "key": "GhnCarrierAdapter", "name": "GhnCarrierAdapter", "abstract": False, "stereos": ["adapter"], "zone": "pattern",
        "attrs": [("-", "endpointUrl", "String"), ("-", "bearerToken", "String")],
        "ops": [("+", "registerShipment", "String", "order:Order;opKey:String", False), ("+", "verifyCallback", "boolean", "raw:String;sig:String", False)],
    },
    {
        "key": "IMultimodalEncoder", "name": "IMultimodalEncoder", "abstract": True, "stereos": ["interface"], "zone": "pattern",
        "attrs": [],
        "ops": [("+", "encodeText", "float[]", "query:String", True), ("+", "encodeImage", "float[]", "imageBytes:byte[]", True), ("+", "transcribeVoice", "String", "audioBytes:byte[]", True)],
    },
    {
        "key": "ClipWhisperAdapter", "name": "ClipWhisperAdapter", "abstract": False, "stereos": ["adapter"], "zone": "pattern",
        "attrs": [("-", "clipModel", "String"), ("-", "whisperModel", "String")],
        "ops": [("+", "encodeText", "float[]", "query:String", False), ("+", "encodeImage", "float[]", "imageBytes:byte[]", False), ("+", "transcribeVoice", "String", "audioBytes:byte[]", False)],
    },
]
