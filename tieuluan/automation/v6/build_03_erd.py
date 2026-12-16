"""
Build Diagram 3: Unified Data Model / Physical 3NF Entity Relationship Diagram (ERD).
Native Visual Paradigm Orange IDBTable + IDBColumn + IDBForeignKey + IDBForeignKeyConstraint.
100% 1-to-1 mapped from the Design Class Diagram:
  - 4 Table-per-Subclass inheritance trees (solid identifying 1 -> 0..1 subtype FKs)
  - 6 M:N junction / associative tables (composite PKs & AssociationClass mappings)
  - Reflexive FK on Category (ParentCategoryID)
  - All 3NF operational, after-sales, AI, and durable integration tables (62 tables total)
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict, List, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vp_engine as vp

EXPORT_BASE = "03-data-model-erd"
DIAGRAM_TITLE = "V6 | 03 - Data Model (ERD)"
MODEL_PKG = "V6_03_Data_Model_ERD"

# Table definitions: key -> (TableName, [(colName, type, len, scale, pk, nullable, unique)])
TABLES: Dict[str, Tuple[str, List[Tuple[str, str, int, int, int, int, int]]]] = {
    # --- Identity, Security & CRM ---
    "Account": ("Account", [
        ("AccountID",    "bigint",    19, 0, 1, 0, 0),
        ("Email",        "varchar",  254, 0, 0, 0, 1),
        ("PasswordHash", "varchar",  255, 0, 0, 0, 0),
        ("Active",       "bit",        0, 0, 0, 0, 0),
        ("MfaEnabled",   "bit",        0, 0, 0, 0, 0),
        ("TotpSecret",   "varchar",   64, 0, 0, 1, 0),
        ("CreatedAt",    "timestamp",  0, 0, 0, 0, 0),
    ]),
    "SessionToken": ("SessionToken", [
        ("SessionID",    "bigint",    19, 0, 1, 0, 0),
        ("AccountID",    "bigint",    19, 0, 0, 0, 0),
        ("TokenHash",    "varchar",   64, 0, 0, 0, 1),
        ("CsrfToken",    "varchar",   64, 0, 0, 0, 0),
        ("MfaVerified",  "bit",        0, 0, 0, 0, 0),
        ("ExpiresAt",    "timestamp",  0, 0, 0, 0, 0),
    ]),
    "AuditEvent": ("AuditEvent", [
        ("AuditID",      "bigint",    19, 0, 1, 0, 0),
        ("ActorID",      "bigint",    19, 0, 0, 1, 0),
        ("Action",       "varchar",  100, 0, 0, 0, 0),
        ("EntityType",   "varchar",   64, 0, 0, 0, 0),
        ("ReferenceID",  "varchar",  120, 0, 0, 0, 0),
        ("CorrelationID","varchar",   64, 0, 0, 0, 0),
        ("OccurredAt",   "timestamp",  0, 0, 0, 0, 0),
    ]),
    "Administrator": ("Administrator", [
        ("AccountID",      "bigint",  19, 0, 1, 0, 0),
        ("AdminLevel",     "integer", 10, 0, 0, 0, 0),
        ("ClearanceScope", "varchar", 80, 0, 0, 0, 0),
    ]),
    "StaffMember": ("StaffMember", [
        ("AccountID",    "bigint",    19, 0, 1, 0, 0),
        ("EmployeeCode", "varchar",   32, 0, 0, 0, 1),
        ("Department",   "varchar",   80, 0, 0, 0, 0),
        ("Role",         "varchar",   32, 0, 0, 0, 0),
    ]),
    "Customer": ("Customer", [
        ("AccountID",    "bigint",    19, 0, 1, 0, 0),
        ("FullName",     "varchar",  120, 0, 0, 0, 0),
        ("Phone",        "varchar",   30, 0, 0, 0, 0),
        ("CartRevision", "integer",   10, 0, 0, 0, 0),
        ("PreferredFit", "varchar",   30, 0, 0, 1, 0),
    ]),
    "Address": ("Address", [
        ("AddressID",     "bigint",   19, 0, 1, 0, 0),
        ("CustomerID",    "bigint",   19, 0, 0, 0, 0),
        ("RecipientName", "varchar", 120, 0, 0, 0, 0),
        ("Phone",         "varchar",  30, 0, 0, 0, 0),
        ("StreetLine",    "varchar", 255, 0, 0, 0, 0),
        ("City",          "varchar", 120, 0, 0, 0, 0),
        ("IsDefault",     "bit",       0, 0, 0, 0, 0),
    ]),
    "BodyProfile": ("BodyProfile", [
        ("ProfileID",     "bigint",   19, 0, 1, 0, 0),
        ("CustomerID",    "bigint",   19, 0, 0, 0, 1),
        ("HeightCm",      "integer",  10, 0, 0, 0, 0),
        ("WeightKg",      "decimal",   5, 1, 0, 0, 0),
        ("ChestCm",       "integer",  10, 0, 0, 1, 0),
        ("WaistCm",       "integer",  10, 0, 0, 1, 0),
        ("HipCm",         "integer",  10, 0, 0, 1, 0),
    ]),
    "LoyaltyAccount": ("LoyaltyAccount", [
        ("LoyaltyID",     "bigint",   19, 0, 1, 0, 0),
        ("CustomerID",    "bigint",   19, 0, 0, 0, 1),
        ("Tier",          "varchar",  30, 0, 0, 0, 0),
        ("PointsBalance", "integer",  10, 0, 0, 0, 0),
        ("LifetimeSpend", "decimal",  19, 0, 0, 0, 0),
    ]),
    "LoyaltyTransaction": ("LoyaltyTransaction", [
        ("TxID",          "bigint",   19, 0, 1, 0, 0),
        ("LoyaltyID",     "bigint",   19, 0, 0, 0, 0),
        ("PointsDelta",   "integer",  10, 0, 0, 0, 0),
        ("Kind",          "varchar",  30, 0, 0, 0, 0),
        ("ReferenceCode", "varchar",  80, 0, 0, 0, 0),
        ("OccurredAt",    "timestamp", 0, 0, 0, 0, 0),
    ]),
    "Wishlist": ("Wishlist", [
        ("WishlistID", "bigint",   19, 0, 1, 0, 0),
        ("CustomerID", "bigint",   19, 0, 0, 0, 1),
        ("Title",      "varchar", 120, 0, 0, 0, 0),
        ("UpdatedAt",  "timestamp", 0, 0, 0, 0, 0),
    ]),
    "WishlistItem": ("WishlistItem", [
        ("WishlistID", "bigint",   19, 0, 1, 0, 0),
        ("SKU",        "varchar",  64, 0, 1, 0, 0),
        ("AddedAt",    "timestamp", 0, 0, 0, 0, 0),
    ]),
    "Notification": ("Notification", [
        ("NotificationID", "bigint",   19, 0, 1, 0, 0),
        ("CustomerID",     "bigint",   19, 0, 0, 0, 0),
        ("OperationKey",   "varchar", 160, 0, 0, 0, 1),
        ("Channel",        "varchar",  24, 0, 0, 0, 0),
        ("Message",        "varchar", 255, 0, 0, 0, 0),
        ("IsRead",         "bit",       0, 0, 0, 0, 0),
        ("SentAt",         "timestamp", 0, 0, 0, 0, 0),
    ]),
    "SupportTicket": ("SupportTicket", [
        ("TicketID",   "bigint",   19, 0, 1, 0, 0),
        ("CustomerID", "bigint",   19, 0, 0, 0, 0),
        ("StaffID",    "bigint",   19, 0, 0, 1, 0),
        ("TicketCode", "varchar",  40, 0, 0, 0, 1),
        ("Category",   "varchar",  40, 0, 0, 0, 0),
        ("Status",     "varchar",  30, 0, 0, 0, 0),
        ("Subject",    "varchar", 160, 0, 0, 0, 0),
        ("ResolvedAt", "timestamp", 0, 0, 0, 1, 0),
    ]),

    # --- Fashion Catalogue, Merchandising & Sizing ---
    "Category": ("Category", [
        ("CategoryID",       "bigint",  19, 0, 1, 0, 0),
        ("ParentCategoryID", "bigint",  19, 0, 0, 1, 0),
        ("Slug",             "varchar", 120, 0, 0, 0, 1),
        ("Name",             "varchar", 120, 0, 0, 0, 1),
        ("DisplayOrder",     "integer", 10, 0, 0, 0, 0),
    ]),
    "Collection": ("Collection", [
        ("CollectionID", "bigint",   19, 0, 1, 0, 0),
        ("Code",         "varchar",  40, 0, 0, 0, 1),
        ("Name",         "varchar", 120, 0, 0, 0, 0),
        ("Season",       "varchar",  24, 0, 0, 0, 0),
        ("LaunchDate",   "timestamp", 0, 0, 0, 0, 0),
        ("Active",       "bit",       0, 0, 0, 0, 0),
    ]),
    "CollectionProduct": ("CollectionProduct", [
        ("CollectionID", "bigint",  19, 0, 1, 0, 0),
        ("ProductID",    "bigint",  19, 0, 1, 0, 0),
        ("SortOrder",    "integer", 10, 0, 0, 0, 0),
    ]),
    "Lookbook": ("Lookbook", [
        ("LookbookID",    "bigint",  19, 0, 1, 0, 0),
        ("Title",         "varchar", 160, 0, 0, 0, 0),
        ("CoverImageUrl", "varchar", 255, 0, 0, 0, 0),
        ("Published",     "bit",       0, 0, 0, 0, 0),
    ]),
    "LookbookItem": ("LookbookItem", [
        ("LookbookID",   "bigint",  19, 0, 1, 0, 0),
        ("SKU",          "varchar", 64, 0, 1, 0, 0),
        ("DisplayOrder", "integer", 10, 0, 0, 0, 0),
    ]),
    "SizeChart": ("SizeChart", [
        ("ChartID",        "bigint",  19, 0, 1, 0, 0),
        ("Name",           "varchar", 120, 0, 0, 0, 0),
        ("RegionStandard", "varchar",  20, 0, 0, 0, 0),
        ("Version",        "integer", 10, 0, 0, 0, 0),
        ("Active",         "bit",      0, 0, 0, 0, 0),
    ]),
    "SizeMeasurement": ("SizeMeasurement", [
        ("MeasureID", "bigint",  19, 0, 1, 0, 0),
        ("ChartID",   "bigint",  19, 0, 0, 0, 0),
        ("SizeLabel", "varchar", 20, 0, 0, 0, 0),
        ("ChestCm",   "varchar", 30, 0, 0, 1, 0),
        ("WaistCm",   "varchar", 30, 0, 0, 1, 0),
        ("HipCm",     "varchar", 30, 0, 0, 1, 0),
    ]),
    "Product": ("Product", [
        ("ProductID",   "bigint",   19, 0, 1, 0, 0),
        ("CategoryID",  "bigint",   19, 0, 0, 0, 0),
        ("SizeChartID", "bigint",   19, 0, 0, 1, 0),
        ("Slug",        "varchar", 160, 0, 0, 0, 1),
        ("Title",       "varchar", 160, 0, 0, 0, 0),
        ("Material",    "varchar", 200, 0, 0, 0, 0),
        ("Published",   "bit",       0, 0, 0, 0, 0),
        ("Revision",    "integer",  10, 0, 0, 0, 0),
    ]),
    "ApparelGarment": ("ApparelGarment", [
        ("ProductID",  "bigint",  19, 0, 1, 0, 0),
        ("Silhouette", "varchar", 60, 0, 0, 0, 0),
        ("FitType",    "varchar", 40, 0, 0, 0, 0),
        ("FabricGsm",  "integer", 10, 0, 0, 1, 0),
        ("Neckline",   "varchar", 40, 0, 0, 1, 0),
    ]),
    "FootwearItem": ("FootwearItem", [
        ("ProductID",    "bigint",  19, 0, 1, 0, 0),
        ("HeelHeightMm", "integer", 10, 0, 0, 1, 0),
        ("SoleMaterial", "varchar", 60, 0, 0, 0, 0),
        ("ToeShape",     "varchar", 40, 0, 0, 0, 0),
    ]),
    "FashionAccessory": ("FashionAccessory", [
        ("ProductID",      "bigint",  19, 0, 1, 0, 0),
        ("DimensionsCm",   "varchar", 60, 0, 0, 0, 0),
        ("HardwareFinish", "varchar", 60, 0, 0, 1, 0),
        ("ClaspType",      "varchar", 40, 0, 0, 1, 0),
    ]),
    "ProductMedia": ("ProductMedia", [
        ("MediaID",   "bigint",   19, 0, 1, 0, 0),
        ("ProductID", "bigint",   19, 0, 0, 0, 0),
        ("ImageUrl",  "varchar", 255, 0, 0, 0, 0),
        ("ColourTag", "varchar",  40, 0, 0, 1, 0),
        ("SortOrder", "integer",  10, 0, 0, 0, 0),
        ("IsPrimary", "bit",       0, 0, 0, 0, 0),
    ]),
    "ProductVariant": ("ProductVariant", [
        ("SKU",            "varchar",  64, 0, 1, 0, 0),
        ("ProductID",      "bigint",   19, 0, 0, 0, 0),
        ("Barcode",        "varchar",  64, 0, 0, 1, 1),
        ("Size",           "varchar",  20, 0, 0, 0, 0),
        ("Colour",         "varchar",  40, 0, 0, 0, 0),
        ("UnitPrice",      "decimal",  19, 0, 0, 0, 0),
        ("CompareAtPrice", "decimal",  19, 0, 0, 1, 0),
        ("Active",         "bit",       0, 0, 0, 0, 0),
    ]),

    # --- Warehouse, Inventory & Procurement ---
    "Warehouse": ("Warehouse", [
        ("WarehouseID",   "bigint",   19, 0, 1, 0, 0),
        ("Code",          "varchar",  32, 0, 0, 0, 1),
        ("Name",          "varchar", 120, 0, 0, 0, 0),
        ("City",          "varchar", 120, 0, 0, 0, 0),
        ("WarehouseType", "varchar",  30, 0, 0, 0, 0),
        ("IsPickupPoint", "bit",       0, 0, 0, 0, 0),
    ]),
    "InventoryBalance": ("InventoryBalance", [
        ("WarehouseID",  "bigint",  19, 0, 1, 0, 0),
        ("SKU",          "varchar", 64, 0, 1, 0, 0),
        ("OnHand",       "integer", 10, 0, 0, 0, 0),
        ("Reserved",     "integer", 10, 0, 0, 0, 0),
        ("Damaged",      "integer", 10, 0, 0, 0, 0),
        ("ReorderPoint", "integer", 10, 0, 0, 0, 0),
    ]),
    "StockReservation": ("StockReservation", [
        ("ReservationID", "bigint",   19, 0, 1, 0, 0),
        ("OrderID",       "bigint",   19, 0, 0, 0, 0),
        ("SKU",           "varchar",  64, 0, 0, 0, 0),
        ("Quantity",      "integer",  10, 0, 0, 0, 0),
        ("Kind",          "varchar",  20, 0, 0, 0, 0),
        ("Status",        "varchar",  20, 0, 0, 0, 0),
        ("OperationKey",  "varchar", 100, 0, 0, 0, 0),
        ("ExpiresAt",     "timestamp", 0, 0, 0, 0, 0),
    ]),
    "StockMovement": ("StockMovement", [
        ("MovementID",    "bigint",   19, 0, 1, 0, 0),
        ("SKU",           "varchar",  64, 0, 0, 0, 0),
        ("WarehouseID",   "bigint",   19, 0, 0, 0, 0),
        ("ActorID",       "bigint",   19, 0, 0, 1, 0),
        ("QuantityDelta", "integer",  10, 0, 0, 0, 0),
        ("DamagedDelta",  "integer",  10, 0, 0, 0, 0),
        ("MovementType",  "varchar",  32, 0, 0, 0, 0),
        ("ReferenceNo",   "varchar", 160, 0, 0, 0, 0),
        ("OccurredAt",    "timestamp", 0, 0, 0, 0, 0),
    ]),
    "Supplier": ("Supplier", [
        ("SupplierID",   "bigint",   19, 0, 1, 0, 0),
        ("Code",         "varchar",  32, 0, 0, 0, 1),
        ("CompanyName",  "varchar", 160, 0, 0, 0, 0),
        ("ContactEmail", "varchar", 254, 0, 0, 0, 0),
        ("Country",      "varchar",  60, 0, 0, 0, 0),
        ("Active",       "bit",       0, 0, 0, 0, 0),
    ]),
    "PurchaseOrder": ("PurchaseOrder", [
        ("PoID",         "bigint",   19, 0, 1, 0, 0),
        ("SupplierID",   "bigint",   19, 0, 0, 0, 0),
        ("WarehouseID",  "bigint",   19, 0, 0, 0, 0),
        ("PoNumber",     "varchar",  64, 0, 0, 0, 1),
        ("Status",       "varchar",  30, 0, 0, 0, 0),
        ("ExpectedDate", "timestamp", 0, 0, 0, 1, 0),
        ("TotalCost",    "decimal",  19, 0, 0, 0, 0),
    ]),
    "PurchaseOrderLine": ("PurchaseOrderLine", [
        ("PoLineID",    "bigint",  19, 0, 1, 0, 0),
        ("PoID",        "bigint",  19, 0, 0, 0, 0),
        ("SKU",         "varchar", 64, 0, 0, 0, 0),
        ("OrderedQty",  "integer", 10, 0, 0, 0, 0),
        ("ReceivedQty", "integer", 10, 0, 0, 0, 0),
        ("UnitCost",    "decimal", 19, 0, 0, 0, 0),
    ]),

    # --- Cart, Vouchers & Order Core ---
    "Cart": ("Cart", [
        ("CartID",     "bigint",   19, 0, 1, 0, 0),
        ("CustomerID", "bigint",   19, 0, 0, 0, 1),
        ("Revision",   "integer",  10, 0, 0, 0, 0),
        ("UpdatedAt",  "timestamp", 0, 0, 0, 0, 0),
    ]),
    "CartLine": ("CartLine", [
        ("CartLineID", "bigint",   19, 0, 1, 0, 0),
        ("CartID",     "bigint",   19, 0, 0, 0, 0),
        ("SKU",        "varchar",  64, 0, 0, 0, 0),
        ("Quantity",   "integer",  10, 0, 0, 0, 0),
        ("AddedAt",    "timestamp", 0, 0, 0, 0, 0),
    ]),
    "Voucher": ("Voucher", [
        ("VoucherID",     "bigint",   19, 0, 1, 0, 0),
        ("Code",          "varchar",  40, 0, 0, 0, 1),
        ("DiscountType",  "varchar",  24, 0, 0, 0, 0),
        ("DiscountValue", "decimal",  12, 2, 0, 0, 0),
        ("MinOrderTotal", "decimal",  19, 0, 0, 0, 0),
        ("MaxDiscount",   "decimal",  19, 0, 0, 1, 0),
        ("ValidFrom",     "timestamp", 0, 0, 0, 0, 0),
        ("ValidTo",       "timestamp", 0, 0, 0, 0, 0),
        ("UsageLimit",    "integer",  10, 0, 0, 0, 0),
        ("UsedCount",     "integer",  10, 0, 0, 0, 0),
    ]),
    "VoucherRedemption": ("VoucherRedemption", [
        ("RedemptionID",    "bigint",   19, 0, 1, 0, 0),
        ("CustomerID",      "bigint",   19, 0, 0, 0, 0),
        ("VoucherID",       "bigint",   19, 0, 0, 0, 0),
        ("OrderID",         "bigint",   19, 0, 0, 0, 1),
        ("DiscountApplied", "decimal",  19, 0, 0, 0, 0),
        ("RedeemedAt",      "timestamp", 0, 0, 0, 0, 0),
    ]),
    "Orders": ("Orders", [
        ("OrderID",          "bigint",   19, 0, 1, 0, 0),
        ("CustomerID",       "bigint",   19, 0, 0, 0, 0),
        ("VoucherID",        "bigint",   19, 0, 0, 1, 0),
        ("OrderCode",        "varchar",  40, 0, 0, 0, 1),
        ("RequestKey",       "varchar", 100, 0, 0, 0, 0),
        ("QuoteFingerprint", "varchar",  64, 0, 0, 0, 0),
        ("Status",           "varchar",  30, 0, 0, 0, 0),
        ("ShippingFee",      "decimal",  19, 0, 0, 0, 0),
        ("DiscountTotal",    "decimal",  19, 0, 0, 0, 0),
        ("GrandTotal",       "decimal",  19, 0, 0, 0, 0),
        ("ExpiresAt",        "timestamp", 0, 0, 0, 0, 0),
        ("PlacedAt",         "timestamp", 0, 0, 0, 0, 0),
        ("DeliveredAt",      "timestamp", 0, 0, 0, 1, 0),
        ("Version",          "integer",  10, 0, 0, 0, 0),
    ]),
    "OrderLine": ("OrderLine", [
        ("OrderLineID",     "bigint",   19, 0, 1, 0, 0),
        ("OrderID",         "bigint",   19, 0, 0, 0, 0),
        ("SKU",             "varchar",  64, 0, 0, 0, 0),
        ("Quantity",        "integer",  10, 0, 0, 0, 0),
        ("UnitPrice",       "decimal",  19, 0, 0, 0, 0),
        ("LineDiscount",    "decimal",  19, 0, 0, 0, 0),
        ("SkuSnapshot",     "varchar",  64, 0, 0, 0, 0),
        ("VariantSnapshot", "varchar", 255, 0, 0, 0, 0),
    ]),
    "AddressSnapshot": ("AddressSnapshot", [
        ("SnapshotID",    "bigint",   19, 0, 1, 0, 0),
        ("OrderID",       "bigint",   19, 0, 0, 0, 1),
        ("RecipientName", "varchar", 120, 0, 0, 0, 0),
        ("Phone",         "varchar",  30, 0, 0, 0, 0),
        ("StreetLine",    "varchar", 255, 0, 0, 0, 0),
        ("City",          "varchar", 120, 0, 0, 0, 0),
        ("PostalCode",    "varchar",  20, 0, 0, 1, 0),
    ]),

    # --- Payments, Fulfilment & After-Sales ---
    "Payment": ("Payment", [
        ("PaymentID",    "bigint",   19, 0, 1, 0, 0),
        ("OrderID",      "bigint",   19, 0, 0, 0, 0),
        ("OperationKey", "varchar", 160, 0, 0, 0, 1),
        ("ProviderRef",  "varchar", 160, 0, 0, 1, 1),
        ("Amount",       "decimal",  19, 0, 0, 0, 0),
        ("Currency",     "varchar",   3, 0, 0, 0, 0),
        ("Status",       "varchar",  30, 0, 0, 0, 0),
        ("CapturedAt",   "timestamp", 0, 0, 0, 1, 0),
    ]),
    "CardPayment": ("CardPayment", [
        ("PaymentID",         "bigint",   19, 0, 1, 0, 0),
        ("CardBrand",         "varchar",  30, 0, 0, 0, 0),
        ("LastFourDigits",    "varchar",   4, 0, 0, 0, 0),
        ("HostedCheckoutUrl", "varchar", 255, 0, 0, 1, 0),
    ]),
    "EWalletPayment": ("EWalletPayment", [
        ("PaymentID",      "bigint",   19, 0, 1, 0, 0),
        ("WalletProvider", "varchar",  40, 0, 0, 0, 0),
        ("WalletPhone",    "varchar",  30, 0, 0, 1, 0),
        ("DeepLinkUrl",    "varchar", 255, 0, 0, 1, 0),
    ]),
    "BankTransferPayment": ("BankTransferPayment", [
        ("PaymentID",    "bigint",   19, 0, 1, 0, 0),
        ("BankCode",     "varchar",  24, 0, 0, 0, 0),
        ("VietQrRef",    "varchar", 120, 0, 0, 0, 1),
        ("TransferNote", "varchar", 160, 0, 0, 1, 0),
    ]),
    "CashOnDelivery": ("CashOnDelivery", [
        ("PaymentID",     "bigint",   19, 0, 1, 0, 0),
        ("CollectorName", "varchar", 120, 0, 0, 1, 0),
        ("ReceiptNumber", "varchar",  64, 0, 0, 1, 1),
        ("CollectedAt",   "timestamp", 0, 0, 0, 1, 0),
    ]),
    "Carrier": ("Carrier", [
        ("CarrierID",           "bigint",   19, 0, 1, 0, 0),
        ("Code",                "varchar",  32, 0, 0, 0, 1),
        ("Name",                "varchar", 120, 0, 0, 0, 0),
        ("ServiceLevel",        "varchar",  40, 0, 0, 0, 0),
        ("TrackingUrlTemplate", "varchar", 255, 0, 0, 1, 0),
    ]),
    "Shipment": ("Shipment", [
        ("ShipmentID",   "bigint",   19, 0, 1, 0, 0),
        ("OrderID",      "bigint",   19, 0, 0, 0, 0),
        ("CarrierID",    "bigint",   19, 0, 0, 0, 0),
        ("TrackingRef",  "varchar", 160, 0, 0, 0, 1),
        ("Status",       "varchar",  30, 0, 0, 0, 0),
        ("ShippingFee",  "decimal",  19, 0, 0, 0, 0),
        ("DispatchedAt", "timestamp", 0, 0, 0, 1, 0),
        ("DeliveredAt",  "timestamp", 0, 0, 0, 1, 0),
    ]),
    "TrackingEvent": ("TrackingEvent", [
        ("TrackingEventID", "bigint",   19, 0, 1, 0, 0),
        ("ShipmentID",      "bigint",   19, 0, 0, 0, 0),
        ("EventID",         "varchar", 160, 0, 0, 0, 1),
        ("Status",          "varchar",  30, 0, 0, 0, 0),
        ("Location",        "varchar", 120, 0, 0, 1, 0),
        ("OccurredAt",      "timestamp", 0, 0, 0, 0, 0),
    ]),
    "ReturnRequest": ("ReturnRequest", [
        ("ReturnID",     "bigint",   19, 0, 1, 0, 0),
        ("OrderID",      "bigint",   19, 0, 0, 0, 0),
        ("RequestKey",   "varchar", 100, 0, 0, 0, 0),
        ("Status",       "varchar",  30, 0, 0, 0, 0),
        ("ReasonCode",   "varchar",  40, 0, 0, 0, 0),
        ("DecisionNote", "varchar", 255, 0, 0, 1, 0),
        ("RequestedAt",  "timestamp", 0, 0, 0, 0, 0),
    ]),
    "ReturnLine": ("ReturnLine", [
        ("ReturnLineID", "bigint",   19, 0, 1, 0, 0),
        ("ReturnID",     "bigint",   19, 0, 0, 0, 0),
        ("OrderLineID",  "bigint",   19, 0, 0, 0, 0),
        ("Quantity",     "integer",  10, 0, 0, 0, 0),
        ("ReceivedQty",  "integer",  10, 0, 0, 0, 0),
        ("AcceptedQty",  "integer",  10, 0, 0, 0, 0),
        ("SaleableQty",  "integer",  10, 0, 0, 0, 0),
        ("UnitOrdinals", "varchar", 120, 0, 0, 0, 0),
    ]),
    "Inspection": ("Inspection", [
        ("InspectionID",   "bigint",   19, 0, 1, 0, 0),
        ("ReturnLineID",   "bigint",   19, 0, 0, 0, 0),
        ("ReceiptRef",     "varchar", 160, 0, 0, 0, 0),
        ("ReceivedQty",    "integer",  10, 0, 0, 0, 0),
        ("AcceptedQty",    "integer",  10, 0, 0, 0, 0),
        ("SaleableQty",    "integer",  10, 0, 0, 0, 0),
        ("ConditionNotes", "varchar", 255, 0, 0, 1, 0),
        ("InspectedAt",    "timestamp", 0, 0, 0, 0, 0),
    ]),
    "ReturnRemedy": ("ReturnRemedy", [
        ("RemedyID",     "bigint",   19, 0, 1, 0, 0),
        ("ReturnID",     "bigint",   19, 0, 0, 0, 0),
        ("OperationKey", "varchar", 160, 0, 0, 0, 1),
        ("Status",       "varchar",  30, 0, 0, 0, 0),
        ("IssuedAt",     "timestamp", 0, 0, 0, 0, 0),
    ]),
    "RefundRemedy": ("RefundRemedy", [
        ("RemedyID",    "bigint",   19, 0, 1, 0, 0),
        ("PaymentID",   "bigint",   19, 0, 0, 0, 0),
        ("ProviderRef", "varchar", 160, 0, 0, 1, 1),
        ("Amount",      "decimal",  19, 0, 0, 0, 0),
        ("CompletedAt", "timestamp", 0, 0, 0, 1, 0),
    ]),
    "ExchangeRemedy": ("ExchangeRemedy", [
        ("RemedyID",       "bigint",   19, 0, 1, 0, 0),
        ("ReplacementSKU", "varchar",  64, 0, 0, 0, 0),
        ("Quantity",       "integer",  10, 0, 0, 0, 0),
        ("TrackingRef",    "varchar", 160, 0, 0, 1, 1),
        ("ExchangeStatus", "varchar",  30, 0, 0, 0, 0),
    ]),
    "StoreCreditRemedy": ("StoreCreditRemedy", [
        ("RemedyID",      "bigint",   19, 0, 1, 0, 0),
        ("CreditCode",    "varchar",  64, 0, 0, 0, 1),
        ("BalanceAmount", "decimal",  19, 0, 0, 0, 0),
        ("ExpiresAt",     "timestamp", 0, 0, 0, 0, 0),
    ]),
    "RefundAllocation": ("RefundAllocation", [
        ("AllocationID",    "bigint",  19, 0, 1, 0, 0),
        ("RemedyID",        "bigint",  19, 0, 0, 0, 0),
        ("OrderLineID",     "bigint",  19, 0, 0, 0, 0),
        ("UnitOrdinal",     "integer", 10, 0, 0, 0, 0),
        ("AllocatedAmount", "decimal", 19, 0, 0, 0, 0),
    ]),
    "Review": ("Review", [
        ("ReviewID",    "bigint",   19, 0, 1, 0, 0),
        ("CustomerID",  "bigint",   19, 0, 0, 0, 0),
        ("OrderLineID", "bigint",   19, 0, 0, 0, 1),
        ("Rating",      "integer",  10, 0, 0, 0, 0),
        ("FitRating",   "varchar",  24, 0, 0, 1, 0),
        ("Comment",     "varchar", 255, 0, 0, 0, 0),
        ("Published",   "bit",       0, 0, 0, 0, 0),
        ("CreatedAt",   "timestamp", 0, 0, 0, 0, 0),
    ]),

    # --- AI Advisory, Search & Durable Integration ---
    "PolicyDocument": ("PolicyDocument", [
        ("PolicyID",    "bigint",   19, 0, 1, 0, 0),
        ("Title",       "varchar", 160, 0, 0, 0, 0),
        ("SectionCode", "varchar",  40, 0, 0, 0, 1),
        ("Version",     "integer",  10, 0, 0, 0, 0),
        ("Approved",    "bit",       0, 0, 0, 0, 0),
    ]),
    "AdviceSession": ("AdviceSession", [
        ("AdviceID",   "bigint",   19, 0, 1, 0, 0),
        ("CustomerID", "bigint",   19, 0, 0, 1, 0),
        ("QueryText",  "varchar", 255, 0, 0, 0, 0),
        ("IntentType", "varchar",  40, 0, 0, 0, 0),
        ("HandedOff",  "bit",       0, 0, 0, 0, 0),
        ("CreatedAt",  "timestamp", 0, 0, 0, 0, 0),
    ]),
    "PolicyCitation": ("PolicyCitation", [
        ("AdviceID",       "bigint",  19, 0, 1, 0, 0),
        ("PolicyID",       "bigint",  19, 0, 1, 0, 0),
        ("RelevanceScore", "decimal",  5, 3, 0, 0, 0),
    ]),
    "SearchIndex": ("SearchIndex", [
        ("IndexID",        "bigint",   19, 0, 1, 0, 0),
        ("CorpusHash",     "varchar",  64, 0, 0, 0, 1),
        ("EmbeddingModel", "varchar", 120, 0, 0, 0, 0),
        ("Status",         "varchar",  30, 0, 0, 0, 0),
        ("BuiltAt",        "timestamp", 0, 0, 0, 0, 0),
    ]),
    "ProductEmbedding": ("ProductEmbedding", [
        ("EmbeddingID", "bigint",   19, 0, 1, 0, 0),
        ("IndexID",     "bigint",   19, 0, 0, 0, 0),
        ("ProductID",   "bigint",   19, 0, 0, 0, 0),
        ("Dimensions",  "integer",  10, 0, 0, 0, 0),
        ("UpdatedAt",   "timestamp", 0, 0, 0, 0, 0),
    ]),
    "EvaluationRun": ("EvaluationRun", [
        ("RunID",      "bigint",   19, 0, 1, 0, 0),
        ("IndexID",    "bigint",   19, 0, 0, 0, 0),
        ("MetricName", "varchar",  64, 0, 0, 0, 0),
        ("RecallAtK",  "decimal",   5, 4, 0, 0, 0),
        ("MrrScore",   "decimal",   5, 4, 0, 0, 0),
        ("ExecutedAt", "timestamp", 0, 0, 0, 0, 0),
    ]),
    "AIFeedback": ("AIFeedback", [
        ("FeedbackID", "bigint",   19, 0, 1, 0, 0),
        ("CustomerID", "bigint",   19, 0, 0, 1, 0),
        ("IndexID",    "bigint",   19, 0, 0, 1, 0),
        ("Feature",    "varchar",  30, 0, 0, 0, 0),
        ("Helpful",    "bit",       0, 0, 0, 0, 0),
        ("CreatedAt",  "timestamp", 0, 0, 0, 0, 0),
    ]),
    "OutboxCommand": ("OutboxCommand", [
        ("OutboxID",     "bigint",   19, 0, 1, 0, 0),
        ("OperationKey", "varchar", 160, 0, 0, 0, 1),
        ("CommandKind",  "varchar",  32, 0, 0, 0, 0),
        ("Status",       "varchar",  24, 0, 0, 0, 0),
        ("Attempts",     "integer",  10, 0, 0, 0, 0),
        ("NextRetryAt",  "timestamp", 0, 0, 0, 0, 0),
    ]),
    "InboxEvent": ("InboxEvent", [
        ("InboxID",  "bigint",   19, 0, 1, 0, 0),
        ("Provider", "varchar",  32, 0, 0, 0, 0),
        ("EventID",  "varchar", 160, 0, 0, 0, 1),
        ("Status",   "varchar",  24, 0, 0, 0, 0),
        ("Attempts", "integer",  10, 0, 0, 0, 0),
    ]),
}

# Clean 8-row x 9-col grid (66 tables!) aligning parent tables directly above subtypes & children!
GRID_POS: Dict[str, Tuple[int, int]] = {
    # Row 0: Account Root, Tech Security, Catalogue Roots, Supplier, Lookbook
    "SessionToken":       (0, 0),
    "Account":            (0, 1),
    "AuditEvent":         (0, 2),
    "Category":           (0, 3),
    "Collection":         (0, 4),
    "CollectionProduct":  (0, 5),
    "SizeChart":          (0, 6),
    "Supplier":           (0, 7),
    "Lookbook":           (0, 8),

    # Row 1: Account Subtypes, Product Root, Media, SizeMeasurement, Procurement, LookbookItem
    "Administrator":      (1, 0),
    "StaffMember":        (1, 1),
    "Customer":           (1, 2),
    "ProductMedia":       (1, 3),
    "Product":            (1, 4),
    "SizeMeasurement":    (1, 6),
    "PurchaseOrder":      (1, 7),
    "LookbookItem":       (1, 8),

    # Row 2: Customer Extensions, Product Subtypes, Warehouse, PO Line
    "SupportTicket":      (2, 0),
    "Address":            (2, 1),
    "BodyProfile":        (2, 2),
    "ApparelGarment":     (2, 3),
    "FootwearItem":       (2, 4),
    "FashionAccessory":   (2, 5),
    "Warehouse":          (2, 6),
    "PurchaseOrderLine":  (2, 7),
    "StockMovement":      (2, 8),

    # Row 3: Loyalty, Cart, ProductVariant, InventoryBalance(M:N), StockReservation, Wishlist + WishlistItem
    "Notification":       (3, 0),
    "LoyaltyAccount":     (3, 1),
    "Cart":               (3, 2),
    "CartLine":           (3, 3),
    "ProductVariant":     (3, 4),
    "InventoryBalance":   (3, 5),
    "StockReservation":   (3, 6),
    "WishlistItem":       (3, 7),
    "Wishlist":           (3, 8),

    # Row 4: LoyaltyTx, Voucher + Redemption, Orders Core, ReturnRequest/Line/Inspection
    "LoyaltyTransaction": (4, 0),
    "Voucher":            (4, 1),
    "VoucherRedemption":  (4, 2),
    "Orders":             (4, 3),
    "OrderLine":          (4, 4),
    "ReturnRequest":      (4, 5),
    "ReturnLine":         (4, 6),
    "Inspection":         (4, 7),
    "Review":             (4, 8),

    # Row 5: AI Grounded Advice, Payment Root, AddressSnapshot, Shipment/Carrier/Tracking, ReturnRemedy Root
    "PolicyDocument":     (5, 0),
    "PolicyCitation":     (5, 1),
    "AdviceSession":      (5, 2),
    "Payment":            (5, 3),
    "AddressSnapshot":    (5, 4),
    "Shipment":           (5, 5),
    "Carrier":            (5, 6),
    "TrackingEvent":      (5, 7),
    "ReturnRemedy":       (5, 8),

    # Row 6: Payment Subtypes (Cols 1..4), ReturnRemedy Subtypes (Cols 6..8)
    "OutboxCommand":      (6, 0),
    "CardPayment":        (6, 1),
    "EWalletPayment":     (6, 2),
    "BankTransferPayment":(6, 3),
    "CashOnDelivery":     (6, 4),
    "RefundAllocation":   (6, 5),
    "RefundRemedy":       (6, 6),
    "ExchangeRemedy":     (6, 7),
    "StoreCreditRemedy":  (6, 8),

    # Row 7: Durable Inbox & AI Search Index / Embeddings / Evaluation / Feedback
    "InboxEvent":         (7, 0),
    "SearchIndex":        (7, 3),
    "ProductEmbedding":   (7, 4),
    "EvaluationRun":      (7, 5),
    "AIFeedback":         (7, 6),
}

# Subtype Inheritance Trees (identifying=1, subtype=1, 1 -> 0..1, routed via crisp bus)
SUBTYPE_TREES = [
    ("Account",      ["Administrator", "StaffMember", "Customer"], "AccountID", "AccountID", "S"),
    ("Product",      ["ApparelGarment", "FootwearItem", "FashionAccessory"], "ProductID", "ProductID", "S"),
    ("Payment",      ["CardPayment", "EWalletPayment", "BankTransferPayment", "CashOnDelivery"], "PaymentID", "PaymentID", "S"),
    ("ReturnRemedy", ["RefundRemedy", "ExchangeRemedy", "StoreCreditRemedy"], "RemedyID", "RemedyID", "S"),
]

# Foreign Key Relationships: (key, parentTbl, childTbl, parentCol, childCol, identifying, fromMult, toMult, name)
FOREIGN_KEYS = [
    # Reflexive Category FK
    ("fk_cat_self",   "Category",       "Category",          "CategoryID",    "ParentCategoryID", 0, "0..1", "0..*", "parent"),

    # Identity & CRM FKs
    ("fk_acc_sess",   "Account",        "SessionToken",      "AccountID",     "AccountID",        0, "1",    "0..*", "authenticates"),
    ("fk_acc_audit",  "Account",        "AuditEvent",        "AccountID",     "ActorID",          0, "0..1", "0..*", "triggers"),
    ("fk_cust_addr",  "Customer",       "Address",           "AccountID",     "CustomerID",       0, "1",    "0..*", "keeps"),
    ("fk_cust_body",  "Customer",       "BodyProfile",       "AccountID",     "CustomerID",       0, "1",    "0..1", "maintains"),
    ("fk_cust_loy",   "Customer",       "LoyaltyAccount",    "AccountID",     "CustomerID",       0, "1",    "0..1", "enrols"),
    ("fk_loy_tx",     "LoyaltyAccount", "LoyaltyTransaction","LoyaltyID",     "LoyaltyID",        0, "1",    "0..*", "records"),
    ("fk_cust_wish",  "Customer",       "Wishlist",          "AccountID",     "CustomerID",       0, "1",    "0..1", "owns"),
    ("fk_wish_wi",    "Wishlist",       "WishlistItem",      "WishlistID",    "WishlistID",       1, "1",    "0..*", "contains"),
    ("fk_var_wi",     "ProductVariant", "WishlistItem",      "SKU",           "SKU",              1, "1",    "0..*", "saved in"),
    ("fk_cust_noti",  "Customer",       "Notification",      "AccountID",     "CustomerID",       0, "1",    "0..*", "receives"),
    ("fk_cust_tkt",   "Customer",       "SupportTicket",     "AccountID",     "CustomerID",       0, "1",    "0..*", "opens"),
    ("fk_staff_tkt",  "StaffMember",    "SupportTicket",     "AccountID",     "StaffID",          0, "0..1", "0..*", "handles"),

    # Catalogue & Merchandising FKs
    ("fk_cat_prod",   "Category",       "Product",           "CategoryID",    "CategoryID",       0, "1",    "0..*", "classifies"),
    ("fk_sc_prod",    "SizeChart",      "Product",           "ChartID",       "SizeChartID",      0, "0..1", "0..*", "guides"),
    ("fk_sc_meas",    "SizeChart",      "SizeMeasurement",   "ChartID",       "ChartID",          0, "1",    "1..*", "defines"),
    ("fk_col_cp",     "Collection",     "CollectionProduct", "CollectionID",  "CollectionID",     1, "1",    "0..*", "curates"),
    ("fk_prod_cp",    "Product",        "CollectionProduct", "ProductID",     "ProductID",        1, "1",    "0..*", "featured in"),
    ("fk_look_li",    "Lookbook",       "LookbookItem",      "LookbookID",    "LookbookID",       1, "1",    "1..*", "styles"),
    ("fk_var_li",     "ProductVariant", "LookbookItem",      "SKU",           "SKU",              1, "1",    "0..*", "appears in"),
    ("fk_prod_med",   "Product",        "ProductMedia",      "ProductID",     "ProductID",        0, "1",    "1..*", "displays"),
    ("fk_prod_var",   "Product",        "ProductVariant",    "ProductID",     "ProductID",        0, "1",    "1..*", "offers"),

    # Warehouse, Inventory & Procurement FKs
    ("fk_wh_inv",     "Warehouse",      "InventoryBalance",  "WarehouseID",   "WarehouseID",      1, "1",    "0..*", "stocks"),
    ("fk_var_inv",    "ProductVariant", "InventoryBalance",  "SKU",           "SKU",              1, "1",    "0..*", "tracked at"),
    ("fk_sup_po",     "Supplier",       "PurchaseOrder",     "SupplierID",    "SupplierID",       0, "1",    "0..*", "fulfils"),
    ("fk_wh_po",      "Warehouse",      "PurchaseOrder",     "WarehouseID",   "WarehouseID",      0, "1",    "0..*", "receives"),
    ("fk_po_pol",     "PurchaseOrder",  "PurchaseOrderLine", "PoID",          "PoID",             0, "1",    "1..*", "contains"),
    ("fk_var_pol",    "ProductVariant", "PurchaseOrderLine", "SKU",           "SKU",              0, "1",    "0..*", "ordered in"),
    ("fk_var_mov",    "ProductVariant", "StockMovement",     "SKU",           "SKU",              0, "1",    "0..*", "adjusted by"),
    ("fk_wh_mov",     "Warehouse",      "StockMovement",     "WarehouseID",   "WarehouseID",      0, "1",    "0..*", "logs"),
    ("fk_staff_mov",  "StaffMember",    "StockMovement",     "AccountID",     "ActorID",          0, "0..1", "0..*", "authorizes"),

    # Cart, Vouchers & Orders Core FKs
    ("fk_cust_cart",  "Customer",       "Cart",              "AccountID",     "CustomerID",       0, "1",    "0..1", "owns"),
    ("fk_cart_cl",    "Cart",           "CartLine",          "CartID",        "CartID",           0, "1",    "0..*", "contains"),
    ("fk_var_cl",     "ProductVariant", "CartLine",          "SKU",           "SKU",              0, "1",    "0..*", "selected by"),
    ("fk_cust_vred",  "Customer",       "VoucherRedemption", "AccountID",     "CustomerID",       0, "1",    "0..*", "redeems"),
    ("fk_vouch_vred", "Voucher",        "VoucherRedemption", "VoucherID",     "VoucherID",        0, "1",    "0..*", "used in"),
    ("fk_ord_vred",   "Orders",         "VoucherRedemption", "OrderID",       "OrderID",          0, "1",    "0..1", "records"),
    ("fk_cust_ord",   "Customer",       "Orders",            "AccountID",     "CustomerID",       0, "1",    "0..*", "places"),
    ("fk_vouch_ord",  "Voucher",        "Orders",            "VoucherID",     "VoucherID",        0, "0..1", "0..*", "discounts"),
    ("fk_ord_ol",     "Orders",         "OrderLine",         "OrderID",       "OrderID",          0, "1",    "1..*", "contains"),
    ("fk_var_ol",     "ProductVariant", "OrderLine",         "SKU",           "SKU",              0, "1",    "0..*", "purchased in"),
    ("fk_ord_snap",   "Orders",         "AddressSnapshot",   "OrderID",       "OrderID",          0, "1",    "1",    "ships to"),
    ("fk_ord_res",    "Orders",         "StockReservation",  "OrderID",       "OrderID",          0, "1",    "0..*", "reserves"),
    ("fk_var_res",    "ProductVariant", "StockReservation",  "SKU",           "SKU",              0, "1",    "0..*", "locked by"),

    # Payments, Fulfilment & After-Sales FKs
    ("fk_ord_pay",    "Orders",         "Payment",           "OrderID",       "OrderID",          0, "1",    "0..*", "paid by"),
    ("fk_ord_shp",    "Orders",         "Shipment",          "OrderID",       "OrderID",          0, "1",    "0..*", "shipped via"),
    ("fk_car_shp",    "Carrier",        "Shipment",          "CarrierID",     "CarrierID",        0, "1",    "0..*", "carries"),
    ("fk_shp_evt",    "Shipment",       "TrackingEvent",     "ShipmentID",    "ShipmentID",       0, "1",    "0..*", "logs"),
    ("fk_ord_ret",    "Orders",         "ReturnRequest",     "OrderID",       "OrderID",          0, "1",    "0..*", "initiates"),
    ("fk_ret_rl",     "ReturnRequest",  "ReturnLine",        "ReturnID",      "ReturnID",         0, "1",    "1..*", "includes"),
    ("fk_ol_rl",      "OrderLine",      "ReturnLine",        "OrderLineID",   "OrderLineID",      0, "1",    "0..*", "returned by"),
    ("fk_rl_insp",    "ReturnLine",     "Inspection",        "ReturnLineID",  "ReturnLineID",     0, "1",    "0..*", "inspected by"),
    ("fk_ret_rem",    "ReturnRequest",  "ReturnRemedy",      "ReturnID",      "ReturnID",         0, "1",    "0..*", "resolves via"),
    ("fk_pay_ref",    "Payment",        "RefundRemedy",      "PaymentID",     "PaymentID",        0, "1",    "0..*", "refunded by"),
    ("fk_var_ex",     "ProductVariant", "ExchangeRemedy",    "SKU",           "ReplacementSKU",   0, "1",    "0..*", "replaces with"),
    ("fk_ref_alloc",  "RefundRemedy",   "RefundAllocation",  "RemedyID",      "RemedyID",         0, "1",    "1..*", "allocates"),
    ("fk_ol_alloc",   "OrderLine",      "RefundAllocation",  "OrderLineID",   "OrderLineID",      0, "1",    "0..*", "entitles"),
    ("fk_cust_rev",   "Customer",       "Review",            "AccountID",     "CustomerID",       0, "1",    "0..*", "writes"),
    ("fk_ol_rev",     "OrderLine",      "Review",            "OrderLineID",   "OrderLineID",      0, "1",    "0..1", "reviewed by"),

    # AI Advisory & Search Index FKs
    ("fk_cust_adv",   "Customer",       "AdviceSession",     "AccountID",     "CustomerID",       0, "0..1", "0..*", "asks"),
    ("fk_adv_cit",    "AdviceSession",  "PolicyCitation",    "AdviceID",      "AdviceID",         1, "1",    "0..*", "cites"),
    ("fk_pol_cit",    "PolicyDocument", "PolicyCitation",    "PolicyID",      "PolicyID",         1, "1",    "0..*", "cited in"),
    ("fk_idx_emb",    "SearchIndex",    "ProductEmbedding",  "IndexID",       "IndexID",          0, "1",    "0..*", "stores"),
    ("fk_prod_emb",   "Product",        "ProductEmbedding",  "ProductID",     "ProductID",        0, "1",    "0..*", "embedded as"),
    ("fk_idx_eval",   "SearchIndex",    "EvaluationRun",     "IndexID",       "IndexID",          0, "1",    "0..*", "evaluated by"),
    ("fk_idx_fb",     "SearchIndex",    "AIFeedback",        "IndexID",       "IndexID",          0, "0..1", "0..*", "rated by"),
    ("fk_cust_fb",    "Customer",       "AIFeedback",        "AccountID",     "CustomerID",       0, "0..1", "0..*", "submits"),
]


def build_rows(
    boxes: Dict[str, vp.Box],
    routed_fks: Dict[str, List[Tuple[int, int]]],
    measure_only: bool = False,
) -> List[List[object]]:
    save_path = "" if measure_only else str(vp.V6_VPP)
    rows: List[List[object]] = [
        ["BUILD_ERD", EXPORT_BASE, DIAGRAM_TITLE, MODEL_PKG, save_path, "1" if measure_only else "0"]
    ]
    for key in GRID_POS:
        tname, cols = TABLES[key]
        b = boxes[key]
        # Keep VP's classic native orange ERD color (empty hex = VP default orange)
        rows.append(["TBL", key, tname, b.x, b.y, b.w, b.h, ""])
        for col_name, ctype, clen, cscale, pk, nullable, unique in cols:
            rows.append(["COL", key, col_name, ctype, clen, cscale, pk, nullable, unique, ""])

    if not measure_only:
        # Subtype identifying FKs (Table-per-Subclass inheritance!)
        for parent_k, children, pcol, ccol, _ in SUBTYPE_TREES:
            for ck in children:
                fk_k = f"sub_{parent_k}_{ck}"
                rows.append(["FK", fk_k, parent_k, ck, pcol, ccol, "1", "1", "1", "0..1", "", "", "", vp.format_points(routed_fks[fk_k])])

        # All other FKs
        for fk in FOREIGN_KEYS:
            fk_k, pk_t, ck_t, pcol, ccol, ident, fm, tm, name = fk
            rows.append(["FK", fk_k, pk_t, ck_t, pcol, ccol, str(ident), "0", fm, tm, "", "", name, vp.format_points(routed_fks[fk_k])])

    return rows


def compute_grid_boxes(measured: Dict[str, Tuple[int, int]], col_gap: int = 165, row_gap: int = 125):
    max_r = max(r for r, _ in GRID_POS.values()) + 1
    max_c = max(c for _, c in GRID_POS.values()) + 1
    col_w = [220] * max_c
    row_h = [100] * max_r
    padded: Dict[str, Tuple[int, int]] = {}
    for k, (r, c) in GRID_POS.items():
        mw, mh = measured.get(k, (250, 150))
        # Extra width padding (+44px) so right-aligned N and U constraint badges never touch the border!
        w = max(210, mw + 44)
        h = max(85, mh + 18)
        padded[k] = (w, h)
        col_w[c] = max(col_w[c], w)
        row_h[r] = max(row_h[r], h)

    margin_x, margin_y = 140, 110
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
            raise ValueError(f"Duplicate cell {rc}: {seen[rc]} and {k}")
        seen[rc] = k
    assert set(GRID_POS.keys()) == set(TABLES.keys()), f"Mismatch: {set(GRID_POS) ^ set(TABLES)}"

    dummy = {k: vp.Box(k, 50 + (i % 9) * 300, 50 + (i // 9) * 240, 260, 160) for i, k in enumerate(GRID_POS)}
    print("Pass 1: Native VP table measurement...", flush=True)
    print(" ", vp.send_vp_job(build_rows(dummy, {}, measure_only=True)), flush=True)
    measured = vp.read_measured(EXPORT_BASE)
    print(f"  Measured {len(measured)} orange ERD tables.", flush=True)

    boxes, x_ch, y_ch = compute_grid_boxes(measured, col_gap=170, row_gap=130)
    router = vp.OrthogonalRouter(boxes, x_ch, y_ch, box_pad=12, stub_len=24)

    routed: Dict[str, List[Tuple[int, int]]] = {}
    audit_map: Dict[str, Tuple[str, str, List[Tuple[int, int]]]] = {}

    for parent_k, children, _, _, side in SUBTYPE_TREES:
        bus = router.route_tree_bus(parent_k, children, parent_side=side)
        for ck, pts in bus.items():
            rk = f"sub_{parent_k}_{ck}"
            routed[rk] = pts
            audit_map[rk] = (parent_k, ck, pts)

    edge_dicts = [{"key": fk[0], "from": fk[1], "to": fk[2]} for fk in FOREIGN_KEYS]
    vp.assign_spread_ratios(edge_dicts, boxes)
    edge_dicts.sort(key=lambda e: abs(boxes[e["from"]].cx - boxes[e["to"]].cx) + abs(boxes[e["from"]].cy - boxes[e["to"]].cy))

    for e in edge_dicts:
        rk, fk, tk = e["key"], e["from"], e["to"]
        pts = router.route_self_loop(fk) if fk == tk else router.route_edge(fk, tk, e["from_side"], e["to_side"], e["from_ratio"], e["to_ratio"])
        routed[rk] = pts
        audit_map[rk] = (fk, tk, pts)

    stats = vp.audit_routes(boxes, audit_map)
    print("  Layout audit:", stats, flush=True)
    if stats["box_overlaps"]:
        raise RuntimeError(f"Box overlaps detected: {stats['box_overlaps']}")

    print("Pass 2: Rendering & exporting Native Orange ERD...", flush=True)
    print(" ", vp.send_vp_job(build_rows(boxes, routed, measure_only=False)), flush=True)


if __name__ == "__main__":
    main()
