-- =============================================================================
-- Atelier Fashion E-Commerce — V6 Enterprise Edition (67 Tables)
-- Auto-generated 1-to-1 from the Visual Paradigm Physical 3NF ERD (67 tables)
-- =============================================================================
PRAGMA foreign_keys = ON;

CREATE TABLE Account (
    AccountID            INTEGER          NOT NULL,
    Email                VARCHAR(254)     NOT NULL UNIQUE,
    PasswordHash         VARCHAR(255)     NOT NULL,
    Active               INTEGER          NOT NULL,
    MfaEnabled           INTEGER          NOT NULL,
    TotpSecret           VARCHAR(64),
    CreatedAt            TEXT             NOT NULL,
    PRIMARY KEY (AccountID)
);

CREATE TABLE SessionToken (
    SessionID            INTEGER          NOT NULL,
    AccountID            INTEGER          NOT NULL,
    TokenHash            VARCHAR(64)      NOT NULL UNIQUE,
    CsrfToken            VARCHAR(64)      NOT NULL,
    MfaVerified          INTEGER          NOT NULL,
    ExpiresAt            TEXT             NOT NULL,
    PRIMARY KEY (SessionID),
    FOREIGN KEY (AccountID) REFERENCES Account(AccountID)
);

CREATE TABLE AuditEvent (
    AuditID              INTEGER          NOT NULL,
    ActorID              INTEGER,
    Action               VARCHAR(100)     NOT NULL,
    EntityType           VARCHAR(64)      NOT NULL,
    ReferenceID          VARCHAR(120)     NOT NULL,
    CorrelationID        VARCHAR(64)      NOT NULL,
    OccurredAt           TEXT             NOT NULL,
    PRIMARY KEY (AuditID),
    FOREIGN KEY (ActorID) REFERENCES Account(AccountID)
);

CREATE TABLE Administrator (
    AccountID            INTEGER          NOT NULL,
    AdminLevel           INTEGER          NOT NULL,
    ClearanceScope       VARCHAR(80)      NOT NULL,
    PRIMARY KEY (AccountID),
    FOREIGN KEY (AccountID) REFERENCES Account(AccountID) ON DELETE CASCADE
);

CREATE TABLE StaffMember (
    AccountID            INTEGER          NOT NULL,
    EmployeeCode         VARCHAR(32)      NOT NULL UNIQUE,
    Department           VARCHAR(80)      NOT NULL,
    Role                 VARCHAR(32)      NOT NULL,
    PRIMARY KEY (AccountID),
    FOREIGN KEY (AccountID) REFERENCES Account(AccountID) ON DELETE CASCADE
);

CREATE TABLE Customer (
    AccountID            INTEGER          NOT NULL,
    FullName             VARCHAR(120)     NOT NULL,
    Phone                VARCHAR(30)      NOT NULL,
    CartRevision         INTEGER          NOT NULL,
    PreferredFit         VARCHAR(30),
    PRIMARY KEY (AccountID),
    FOREIGN KEY (AccountID) REFERENCES Account(AccountID) ON DELETE CASCADE
);

CREATE TABLE Address (
    AddressID            INTEGER          NOT NULL,
    CustomerID           INTEGER          NOT NULL,
    RecipientName        VARCHAR(120)     NOT NULL,
    Phone                VARCHAR(30)      NOT NULL,
    StreetLine           VARCHAR(255)     NOT NULL,
    City                 VARCHAR(120)     NOT NULL,
    IsDefault            INTEGER          NOT NULL,
    PRIMARY KEY (AddressID),
    FOREIGN KEY (CustomerID) REFERENCES Customer(AccountID)
);

CREATE TABLE BodyProfile (
    ProfileID            INTEGER          NOT NULL,
    CustomerID           INTEGER          NOT NULL UNIQUE,
    HeightCm             INTEGER          NOT NULL,
    WeightKg             DECIMAL(5, 1)    NOT NULL,
    ChestCm              INTEGER,
    WaistCm              INTEGER,
    HipCm                INTEGER,
    PRIMARY KEY (ProfileID),
    FOREIGN KEY (CustomerID) REFERENCES Customer(AccountID)
);

CREATE TABLE LoyaltyAccount (
    LoyaltyID            INTEGER          NOT NULL,
    CustomerID           INTEGER          NOT NULL UNIQUE,
    Tier                 VARCHAR(30)      NOT NULL,
    PointsBalance        INTEGER          NOT NULL,
    LifetimeSpend        DECIMAL(19, 0)   NOT NULL,
    PRIMARY KEY (LoyaltyID),
    FOREIGN KEY (CustomerID) REFERENCES Customer(AccountID)
);

CREATE TABLE LoyaltyTransaction (
    TxID                 INTEGER          NOT NULL,
    LoyaltyID            INTEGER          NOT NULL,
    PointsDelta          INTEGER          NOT NULL,
    Kind                 VARCHAR(30)      NOT NULL,
    ReferenceCode        VARCHAR(80)      NOT NULL,
    OccurredAt           TEXT             NOT NULL,
    PRIMARY KEY (TxID),
    FOREIGN KEY (LoyaltyID) REFERENCES LoyaltyAccount(LoyaltyID)
);

CREATE TABLE Wishlist (
    WishlistID           INTEGER          NOT NULL,
    CustomerID           INTEGER          NOT NULL UNIQUE,
    Title                VARCHAR(120)     NOT NULL,
    UpdatedAt            TEXT             NOT NULL,
    PRIMARY KEY (WishlistID),
    FOREIGN KEY (CustomerID) REFERENCES Customer(AccountID)
);

CREATE TABLE Notification (
    NotificationID       INTEGER          NOT NULL,
    CustomerID           INTEGER          NOT NULL,
    OperationKey         VARCHAR(160)     NOT NULL UNIQUE,
    Channel              VARCHAR(24)      NOT NULL,
    Message              VARCHAR(255)     NOT NULL,
    IsRead               INTEGER          NOT NULL,
    SentAt               TEXT             NOT NULL,
    PRIMARY KEY (NotificationID),
    FOREIGN KEY (CustomerID) REFERENCES Customer(AccountID)
);

CREATE TABLE SupportTicket (
    TicketID             INTEGER          NOT NULL,
    CustomerID           INTEGER          NOT NULL,
    StaffID              INTEGER,
    TicketCode           VARCHAR(40)      NOT NULL UNIQUE,
    Category             VARCHAR(40)      NOT NULL,
    Status               VARCHAR(30)      NOT NULL,
    Subject              VARCHAR(160)     NOT NULL,
    ResolvedAt           TEXT,
    PRIMARY KEY (TicketID),
    FOREIGN KEY (CustomerID) REFERENCES Customer(AccountID),
    FOREIGN KEY (StaffID) REFERENCES StaffMember(AccountID)
);

CREATE TABLE Category (
    CategoryID           INTEGER          NOT NULL,
    ParentCategoryID     INTEGER,
    Slug                 VARCHAR(120)     NOT NULL UNIQUE,
    Name                 VARCHAR(120)     NOT NULL UNIQUE,
    DisplayOrder         INTEGER          NOT NULL,
    PRIMARY KEY (CategoryID),
    FOREIGN KEY (ParentCategoryID) REFERENCES Category(CategoryID)
);

CREATE TABLE Collection (
    CollectionID         INTEGER          NOT NULL,
    Code                 VARCHAR(40)      NOT NULL UNIQUE,
    Name                 VARCHAR(120)     NOT NULL,
    Season               VARCHAR(24)      NOT NULL,
    LaunchDate           TEXT             NOT NULL,
    Active               INTEGER          NOT NULL,
    PRIMARY KEY (CollectionID)
);

CREATE TABLE Lookbook (
    LookbookID           INTEGER          NOT NULL,
    Title                VARCHAR(160)     NOT NULL,
    CoverImageUrl        VARCHAR(255)     NOT NULL,
    Published            INTEGER          NOT NULL,
    PRIMARY KEY (LookbookID)
);

CREATE TABLE SizeChart (
    ChartID              INTEGER          NOT NULL,
    Name                 VARCHAR(120)     NOT NULL,
    RegionStandard       VARCHAR(20)      NOT NULL,
    Version              INTEGER          NOT NULL,
    Active               INTEGER          NOT NULL,
    PRIMARY KEY (ChartID)
);

CREATE TABLE SizeMeasurement (
    MeasureID            INTEGER          NOT NULL,
    ChartID              INTEGER          NOT NULL,
    SizeLabel            VARCHAR(20)      NOT NULL,
    ChestCm              VARCHAR(30),
    WaistCm              VARCHAR(30),
    HipCm                VARCHAR(30),
    PRIMARY KEY (MeasureID),
    FOREIGN KEY (ChartID) REFERENCES SizeChart(ChartID)
);

CREATE TABLE Product (
    ProductID            INTEGER          NOT NULL,
    CategoryID           INTEGER          NOT NULL,
    SizeChartID          INTEGER,
    Slug                 VARCHAR(160)     NOT NULL UNIQUE,
    Title                VARCHAR(160)     NOT NULL,
    Material             VARCHAR(200)     NOT NULL,
    Published            INTEGER          NOT NULL,
    Revision             INTEGER          NOT NULL,
    PRIMARY KEY (ProductID),
    FOREIGN KEY (CategoryID) REFERENCES Category(CategoryID),
    FOREIGN KEY (SizeChartID) REFERENCES SizeChart(ChartID)
);

CREATE TABLE ApparelGarment (
    ProductID            INTEGER          NOT NULL,
    Silhouette           VARCHAR(60)      NOT NULL,
    FitType              VARCHAR(40)      NOT NULL,
    FabricGsm            INTEGER,
    Neckline             VARCHAR(40),
    PRIMARY KEY (ProductID),
    FOREIGN KEY (ProductID) REFERENCES Product(ProductID) ON DELETE CASCADE
);

CREATE TABLE FootwearItem (
    ProductID            INTEGER          NOT NULL,
    HeelHeightMm         INTEGER,
    SoleMaterial         VARCHAR(60)      NOT NULL,
    ToeShape             VARCHAR(40)      NOT NULL,
    PRIMARY KEY (ProductID),
    FOREIGN KEY (ProductID) REFERENCES Product(ProductID) ON DELETE CASCADE
);

CREATE TABLE FashionAccessory (
    ProductID            INTEGER          NOT NULL,
    DimensionsCm         VARCHAR(60)      NOT NULL,
    HardwareFinish       VARCHAR(60),
    ClaspType            VARCHAR(40),
    PRIMARY KEY (ProductID),
    FOREIGN KEY (ProductID) REFERENCES Product(ProductID) ON DELETE CASCADE
);

CREATE TABLE ProductMedia (
    MediaID              INTEGER          NOT NULL,
    ProductID            INTEGER          NOT NULL,
    ImageUrl             VARCHAR(255)     NOT NULL,
    ColourTag            VARCHAR(40),
    SortOrder            INTEGER          NOT NULL,
    IsPrimary            INTEGER          NOT NULL,
    PRIMARY KEY (MediaID),
    FOREIGN KEY (ProductID) REFERENCES Product(ProductID)
);

CREATE TABLE ProductVariant (
    SKU                  VARCHAR(64)      NOT NULL,
    ProductID            INTEGER          NOT NULL,
    Barcode              VARCHAR(64)      UNIQUE,
    Size                 VARCHAR(20)      NOT NULL,
    Colour               VARCHAR(40)      NOT NULL,
    UnitPrice            DECIMAL(19, 0)   NOT NULL,
    CompareAtPrice       DECIMAL(19, 0),
    Active               INTEGER          NOT NULL,
    PRIMARY KEY (SKU),
    FOREIGN KEY (ProductID) REFERENCES Product(ProductID),
    CHECK (UnitPrice >= 0)
);

CREATE TABLE Warehouse (
    WarehouseID          INTEGER          NOT NULL,
    Code                 VARCHAR(32)      NOT NULL UNIQUE,
    Name                 VARCHAR(120)     NOT NULL,
    City                 VARCHAR(120)     NOT NULL,
    WarehouseType        VARCHAR(30)      NOT NULL,
    IsPickupPoint        INTEGER          NOT NULL,
    PRIMARY KEY (WarehouseID)
);

CREATE TABLE InventoryBalance (
    WarehouseID          INTEGER          NOT NULL,
    SKU                  VARCHAR(64)      NOT NULL,
    OnHand               INTEGER          NOT NULL,
    Reserved             INTEGER          NOT NULL,
    Damaged              INTEGER          NOT NULL,
    ReorderPoint         INTEGER          NOT NULL,
    PRIMARY KEY (WarehouseID, SKU),
    FOREIGN KEY (WarehouseID) REFERENCES Warehouse(WarehouseID) ON DELETE CASCADE,
    FOREIGN KEY (SKU) REFERENCES ProductVariant(SKU) ON DELETE CASCADE,
    CHECK (OnHand >= 0 AND Reserved >= 0 AND Reserved <= OnHand AND Damaged >= 0)
);

CREATE TABLE StockMovement (
    MovementID           INTEGER          NOT NULL,
    SKU                  VARCHAR(64)      NOT NULL,
    WarehouseID          INTEGER          NOT NULL,
    ActorID              INTEGER,
    QuantityDelta        INTEGER          NOT NULL,
    DamagedDelta         INTEGER          NOT NULL,
    MovementType         VARCHAR(32)      NOT NULL,
    ReferenceNo          VARCHAR(160)     NOT NULL,
    OccurredAt           TEXT             NOT NULL,
    PRIMARY KEY (MovementID),
    FOREIGN KEY (SKU) REFERENCES ProductVariant(SKU),
    FOREIGN KEY (WarehouseID) REFERENCES Warehouse(WarehouseID),
    FOREIGN KEY (ActorID) REFERENCES StaffMember(AccountID)
);

CREATE TABLE Supplier (
    SupplierID           INTEGER          NOT NULL,
    Code                 VARCHAR(32)      NOT NULL UNIQUE,
    CompanyName          VARCHAR(160)     NOT NULL,
    ContactEmail         VARCHAR(254)     NOT NULL,
    Country              VARCHAR(60)      NOT NULL,
    Active               INTEGER          NOT NULL,
    PRIMARY KEY (SupplierID)
);

CREATE TABLE PurchaseOrder (
    PoID                 INTEGER          NOT NULL,
    SupplierID           INTEGER          NOT NULL,
    WarehouseID          INTEGER          NOT NULL,
    PoNumber             VARCHAR(64)      NOT NULL UNIQUE,
    Status               VARCHAR(30)      NOT NULL,
    ExpectedDate         TEXT,
    TotalCost            DECIMAL(19, 0)   NOT NULL,
    PRIMARY KEY (PoID),
    FOREIGN KEY (SupplierID) REFERENCES Supplier(SupplierID),
    FOREIGN KEY (WarehouseID) REFERENCES Warehouse(WarehouseID)
);

CREATE TABLE PurchaseOrderLine (
    PoLineID             INTEGER          NOT NULL,
    PoID                 INTEGER          NOT NULL,
    SKU                  VARCHAR(64)      NOT NULL,
    OrderedQty           INTEGER          NOT NULL,
    ReceivedQty          INTEGER          NOT NULL,
    UnitCost             DECIMAL(19, 0)   NOT NULL,
    PRIMARY KEY (PoLineID),
    FOREIGN KEY (PoID) REFERENCES PurchaseOrder(PoID),
    FOREIGN KEY (SKU) REFERENCES ProductVariant(SKU)
);

CREATE TABLE Cart (
    CartID               INTEGER          NOT NULL,
    CustomerID           INTEGER          NOT NULL UNIQUE,
    Revision             INTEGER          NOT NULL,
    UpdatedAt            TEXT             NOT NULL,
    PRIMARY KEY (CartID),
    FOREIGN KEY (CustomerID) REFERENCES Customer(AccountID)
);

CREATE TABLE CartLine (
    CartLineID           INTEGER          NOT NULL,
    CartID               INTEGER          NOT NULL,
    SKU                  VARCHAR(64)      NOT NULL,
    Quantity             INTEGER          NOT NULL,
    AddedAt              TEXT             NOT NULL,
    PRIMARY KEY (CartLineID),
    FOREIGN KEY (CartID) REFERENCES Cart(CartID),
    FOREIGN KEY (SKU) REFERENCES ProductVariant(SKU),
    CHECK (Quantity > 0)
);

CREATE TABLE Voucher (
    VoucherID            INTEGER          NOT NULL,
    Code                 VARCHAR(40)      NOT NULL UNIQUE,
    DiscountType         VARCHAR(24)      NOT NULL,
    DiscountValue        DECIMAL(12, 2)   NOT NULL,
    MinOrderTotal        DECIMAL(19, 0)   NOT NULL,
    MaxDiscount          DECIMAL(19, 0),
    ValidFrom            TEXT             NOT NULL,
    ValidTo              TEXT             NOT NULL,
    UsageLimit           INTEGER          NOT NULL,
    UsedCount            INTEGER          NOT NULL,
    PRIMARY KEY (VoucherID)
);

CREATE TABLE Orders (
    OrderID              INTEGER          NOT NULL,
    CustomerID           INTEGER          NOT NULL,
    VoucherID            INTEGER,
    OrderCode            VARCHAR(40)      NOT NULL UNIQUE,
    RequestKey           VARCHAR(100)     NOT NULL,
    QuoteFingerprint     VARCHAR(64)      NOT NULL,
    Status               VARCHAR(30)      NOT NULL,
    ShippingFee          DECIMAL(19, 0)   NOT NULL,
    DiscountTotal        DECIMAL(19, 0)   NOT NULL,
    GrandTotal           DECIMAL(19, 0)   NOT NULL,
    ExpiresAt            TEXT             NOT NULL,
    PlacedAt             TEXT             NOT NULL,
    DeliveredAt          TEXT,
    Version              INTEGER          NOT NULL,
    PRIMARY KEY (OrderID),
    FOREIGN KEY (CustomerID) REFERENCES Customer(AccountID),
    FOREIGN KEY (VoucherID) REFERENCES Voucher(VoucherID),
    CHECK (ShippingFee >= 0 AND DiscountTotal >= 0 AND GrandTotal >= 0)
);

CREATE TABLE OrderLine (
    OrderLineID          INTEGER          NOT NULL,
    OrderID              INTEGER          NOT NULL,
    SKU                  VARCHAR(64)      NOT NULL,
    Quantity             INTEGER          NOT NULL,
    UnitPrice            DECIMAL(19, 0)   NOT NULL,
    LineDiscount         DECIMAL(19, 0)   NOT NULL,
    SkuSnapshot          VARCHAR(64)      NOT NULL,
    VariantSnapshot      VARCHAR(255)     NOT NULL,
    PRIMARY KEY (OrderLineID),
    FOREIGN KEY (OrderID) REFERENCES Orders(OrderID),
    FOREIGN KEY (SKU) REFERENCES ProductVariant(SKU),
    CHECK (Quantity > 0 AND UnitPrice >= 0 AND LineDiscount >= 0 AND LineDiscount <= Quantity * UnitPrice)
);

CREATE TABLE AddressSnapshot (
    SnapshotID           INTEGER          NOT NULL,
    OrderID              INTEGER          NOT NULL UNIQUE,
    RecipientName        VARCHAR(120)     NOT NULL,
    Phone                VARCHAR(30)      NOT NULL,
    StreetLine           VARCHAR(255)     NOT NULL,
    City                 VARCHAR(120)     NOT NULL,
    PostalCode           VARCHAR(20),
    PRIMARY KEY (SnapshotID),
    FOREIGN KEY (OrderID) REFERENCES Orders(OrderID)
);

CREATE TABLE Payment (
    PaymentID            INTEGER          NOT NULL,
    OrderID              INTEGER          NOT NULL,
    OperationKey         VARCHAR(160)     NOT NULL UNIQUE,
    ProviderRef          VARCHAR(160)     UNIQUE,
    Amount               DECIMAL(19, 0)   NOT NULL,
    Currency             VARCHAR(3)       NOT NULL,
    Status               VARCHAR(30)      NOT NULL,
    CapturedAt           TEXT,
    PRIMARY KEY (PaymentID),
    FOREIGN KEY (OrderID) REFERENCES Orders(OrderID)
);

CREATE TABLE CardPayment (
    PaymentID            INTEGER          NOT NULL,
    CardBrand            VARCHAR(30)      NOT NULL,
    LastFourDigits       VARCHAR(4)       NOT NULL,
    HostedCheckoutUrl    VARCHAR(255),
    PRIMARY KEY (PaymentID),
    FOREIGN KEY (PaymentID) REFERENCES Payment(PaymentID) ON DELETE CASCADE
);

CREATE TABLE EWalletPayment (
    PaymentID            INTEGER          NOT NULL,
    WalletProvider       VARCHAR(40)      NOT NULL,
    WalletPhone          VARCHAR(30),
    DeepLinkUrl          VARCHAR(255),
    PRIMARY KEY (PaymentID),
    FOREIGN KEY (PaymentID) REFERENCES Payment(PaymentID) ON DELETE CASCADE
);

CREATE TABLE BankTransferPayment (
    PaymentID            INTEGER          NOT NULL,
    BankCode             VARCHAR(24)      NOT NULL,
    VietQrRef            VARCHAR(120)     NOT NULL UNIQUE,
    TransferNote         VARCHAR(160),
    PRIMARY KEY (PaymentID),
    FOREIGN KEY (PaymentID) REFERENCES Payment(PaymentID) ON DELETE CASCADE
);

CREATE TABLE CashOnDelivery (
    PaymentID            INTEGER          NOT NULL,
    CollectorName        VARCHAR(120),
    ReceiptNumber        VARCHAR(64)      UNIQUE,
    CollectedAt          TEXT,
    PRIMARY KEY (PaymentID),
    FOREIGN KEY (PaymentID) REFERENCES Payment(PaymentID) ON DELETE CASCADE
);

CREATE TABLE Carrier (
    CarrierID            INTEGER          NOT NULL,
    Code                 VARCHAR(32)      NOT NULL UNIQUE,
    Name                 VARCHAR(120)     NOT NULL,
    ServiceLevel         VARCHAR(40)      NOT NULL,
    TrackingUrlTemplate  VARCHAR(255),
    PRIMARY KEY (CarrierID)
);

CREATE TABLE Shipment (
    ShipmentID           INTEGER          NOT NULL,
    OrderID              INTEGER          NOT NULL,
    CarrierID            INTEGER          NOT NULL,
    TrackingRef          VARCHAR(160)     NOT NULL UNIQUE,
    Status               VARCHAR(30)      NOT NULL,
    ShippingFee          DECIMAL(19, 0)   NOT NULL,
    DispatchedAt         TEXT,
    DeliveredAt          TEXT,
    PRIMARY KEY (ShipmentID),
    FOREIGN KEY (OrderID) REFERENCES Orders(OrderID),
    FOREIGN KEY (CarrierID) REFERENCES Carrier(CarrierID)
);

CREATE TABLE TrackingEvent (
    TrackingEventID      INTEGER          NOT NULL,
    ShipmentID           INTEGER          NOT NULL,
    EventID              VARCHAR(160)     NOT NULL UNIQUE,
    Status               VARCHAR(30)      NOT NULL,
    Location             VARCHAR(120),
    OccurredAt           TEXT             NOT NULL,
    PRIMARY KEY (TrackingEventID),
    FOREIGN KEY (ShipmentID) REFERENCES Shipment(ShipmentID)
);

CREATE TABLE ReturnRequest (
    ReturnID             INTEGER          NOT NULL,
    OrderID              INTEGER          NOT NULL,
    RequestKey           VARCHAR(100)     NOT NULL,
    Status               VARCHAR(30)      NOT NULL,
    ReasonCode           VARCHAR(40)      NOT NULL,
    DecisionNote         VARCHAR(255),
    RequestedAt          TEXT             NOT NULL,
    PRIMARY KEY (ReturnID),
    FOREIGN KEY (OrderID) REFERENCES Orders(OrderID)
);

CREATE TABLE ReturnLine (
    ReturnLineID         INTEGER          NOT NULL,
    ReturnID             INTEGER          NOT NULL,
    OrderLineID          INTEGER          NOT NULL,
    Quantity             INTEGER          NOT NULL,
    ReceivedQty          INTEGER          NOT NULL,
    AcceptedQty          INTEGER          NOT NULL,
    SaleableQty          INTEGER          NOT NULL,
    UnitOrdinals         VARCHAR(120)     NOT NULL,
    PRIMARY KEY (ReturnLineID),
    FOREIGN KEY (ReturnID) REFERENCES ReturnRequest(ReturnID),
    FOREIGN KEY (OrderLineID) REFERENCES OrderLine(OrderLineID),
    CHECK (Quantity > 0 AND SaleableQty >= 0 AND SaleableQty <= AcceptedQty AND AcceptedQty <= ReceivedQty AND ReceivedQty <= Quantity)
);

CREATE TABLE Inspection (
    InspectionID         INTEGER          NOT NULL,
    ReturnLineID         INTEGER          NOT NULL,
    ReceiptRef           VARCHAR(160)     NOT NULL,
    ReceivedQty          INTEGER          NOT NULL,
    AcceptedQty          INTEGER          NOT NULL,
    SaleableQty          INTEGER          NOT NULL,
    ConditionNotes       VARCHAR(255),
    InspectedAt          TEXT             NOT NULL,
    PRIMARY KEY (InspectionID),
    FOREIGN KEY (ReturnLineID) REFERENCES ReturnLine(ReturnLineID)
);

CREATE TABLE ReturnRemedy (
    RemedyID             INTEGER          NOT NULL,
    ReturnID             INTEGER          NOT NULL,
    OperationKey         VARCHAR(160)     NOT NULL UNIQUE,
    Status               VARCHAR(30)      NOT NULL,
    IssuedAt             TEXT             NOT NULL,
    PRIMARY KEY (RemedyID),
    FOREIGN KEY (ReturnID) REFERENCES ReturnRequest(ReturnID)
);

CREATE TABLE RefundRemedy (
    RemedyID             INTEGER          NOT NULL,
    PaymentID            INTEGER          NOT NULL,
    ProviderRef          VARCHAR(160)     UNIQUE,
    Amount               DECIMAL(19, 0)   NOT NULL,
    CompletedAt          TEXT,
    PRIMARY KEY (RemedyID),
    FOREIGN KEY (RemedyID) REFERENCES ReturnRemedy(RemedyID) ON DELETE CASCADE,
    FOREIGN KEY (PaymentID) REFERENCES Payment(PaymentID),
    CHECK (Amount > 0)
);

CREATE TABLE ExchangeRemedy (
    RemedyID             INTEGER          NOT NULL,
    ReplacementSKU       VARCHAR(64)      NOT NULL,
    Quantity             INTEGER          NOT NULL,
    TrackingRef          VARCHAR(160)     UNIQUE,
    ExchangeStatus       VARCHAR(30)      NOT NULL,
    PRIMARY KEY (RemedyID),
    FOREIGN KEY (RemedyID) REFERENCES ReturnRemedy(RemedyID) ON DELETE CASCADE,
    FOREIGN KEY (ReplacementSKU) REFERENCES ProductVariant(SKU)
);

CREATE TABLE StoreCreditRemedy (
    RemedyID             INTEGER          NOT NULL,
    CreditCode           VARCHAR(64)      NOT NULL UNIQUE,
    BalanceAmount        DECIMAL(19, 0)   NOT NULL,
    ExpiresAt            TEXT             NOT NULL,
    PRIMARY KEY (RemedyID),
    FOREIGN KEY (RemedyID) REFERENCES ReturnRemedy(RemedyID) ON DELETE CASCADE
);

CREATE TABLE RefundAllocation (
    AllocationID         INTEGER          NOT NULL,
    RemedyID             INTEGER          NOT NULL,
    OrderLineID          INTEGER          NOT NULL,
    UnitOrdinal          INTEGER          NOT NULL,
    AllocatedAmount      DECIMAL(19, 0)   NOT NULL,
    PRIMARY KEY (AllocationID),
    FOREIGN KEY (RemedyID) REFERENCES RefundRemedy(RemedyID),
    FOREIGN KEY (OrderLineID) REFERENCES OrderLine(OrderLineID)
);

CREATE TABLE Review (
    ReviewID             INTEGER          NOT NULL,
    CustomerID           INTEGER          NOT NULL,
    OrderLineID          INTEGER          NOT NULL UNIQUE,
    Rating               INTEGER          NOT NULL,
    FitRating            VARCHAR(24),
    Comment              VARCHAR(255)     NOT NULL,
    Published            INTEGER          NOT NULL,
    CreatedAt            TEXT             NOT NULL,
    PRIMARY KEY (ReviewID),
    FOREIGN KEY (CustomerID) REFERENCES Customer(AccountID),
    FOREIGN KEY (OrderLineID) REFERENCES OrderLine(OrderLineID),
    CHECK (Rating >= 1 AND Rating <= 5)
);

CREATE TABLE PolicyDocument (
    PolicyID             INTEGER          NOT NULL,
    Title                VARCHAR(160)     NOT NULL,
    SectionCode          VARCHAR(40)      NOT NULL UNIQUE,
    Version              INTEGER          NOT NULL,
    Approved             INTEGER          NOT NULL,
    PRIMARY KEY (PolicyID)
);

CREATE TABLE AdviceSession (
    AdviceID             INTEGER          NOT NULL,
    CustomerID           INTEGER,
    QueryText            VARCHAR(255)     NOT NULL,
    IntentType           VARCHAR(40)      NOT NULL,
    HandedOff            INTEGER          NOT NULL,
    CreatedAt            TEXT             NOT NULL,
    PRIMARY KEY (AdviceID),
    FOREIGN KEY (CustomerID) REFERENCES Customer(AccountID)
);

CREATE TABLE PolicyCitation (
    AdviceID             INTEGER          NOT NULL,
    PolicyID             INTEGER          NOT NULL,
    RelevanceScore       DECIMAL(5, 3)    NOT NULL,
    PRIMARY KEY (AdviceID, PolicyID),
    FOREIGN KEY (AdviceID) REFERENCES AdviceSession(AdviceID) ON DELETE CASCADE,
    FOREIGN KEY (PolicyID) REFERENCES PolicyDocument(PolicyID) ON DELETE CASCADE
);

CREATE TABLE SearchIndex (
    IndexID              INTEGER          NOT NULL,
    CorpusHash           VARCHAR(64)      NOT NULL UNIQUE,
    EmbeddingModel       VARCHAR(120)     NOT NULL,
    Status               VARCHAR(30)      NOT NULL,
    BuiltAt              TEXT             NOT NULL,
    PRIMARY KEY (IndexID)
);

CREATE TABLE ProductEmbedding (
    EmbeddingID          INTEGER          NOT NULL,
    IndexID              INTEGER          NOT NULL,
    ProductID            INTEGER          NOT NULL,
    Dimensions           INTEGER          NOT NULL,
    UpdatedAt            TEXT             NOT NULL,
    PRIMARY KEY (EmbeddingID),
    FOREIGN KEY (IndexID) REFERENCES SearchIndex(IndexID),
    FOREIGN KEY (ProductID) REFERENCES Product(ProductID)
);

CREATE TABLE EvaluationRun (
    RunID                INTEGER          NOT NULL,
    IndexID              INTEGER          NOT NULL,
    MetricName           VARCHAR(64)      NOT NULL,
    RecallAtK            DECIMAL(5, 4)    NOT NULL,
    MrrScore             DECIMAL(5, 4)    NOT NULL,
    ExecutedAt           TEXT             NOT NULL,
    PRIMARY KEY (RunID),
    FOREIGN KEY (IndexID) REFERENCES SearchIndex(IndexID)
);

CREATE TABLE AIFeedback (
    FeedbackID           INTEGER          NOT NULL,
    CustomerID           INTEGER,
    IndexID              INTEGER,
    Feature              VARCHAR(30)      NOT NULL,
    Helpful              INTEGER          NOT NULL,
    CreatedAt            TEXT             NOT NULL,
    PRIMARY KEY (FeedbackID),
    FOREIGN KEY (IndexID) REFERENCES SearchIndex(IndexID),
    FOREIGN KEY (CustomerID) REFERENCES Customer(AccountID)
);

CREATE TABLE OutboxCommand (
    OutboxID             INTEGER          NOT NULL,
    OperationKey         VARCHAR(160)     NOT NULL UNIQUE,
    CommandKind          VARCHAR(32)      NOT NULL,
    Status               VARCHAR(24)      NOT NULL,
    Attempts             INTEGER          NOT NULL,
    NextRetryAt          TEXT             NOT NULL,
    PRIMARY KEY (OutboxID)
);

CREATE TABLE InboxEvent (
    InboxID              INTEGER          NOT NULL,
    Provider             VARCHAR(32)      NOT NULL,
    EventID              VARCHAR(160)     NOT NULL UNIQUE,
    Status               VARCHAR(24)      NOT NULL,
    Attempts             INTEGER          NOT NULL,
    PRIMARY KEY (InboxID)
);

CREATE TABLE WishlistItem (
    WishlistID           INTEGER          NOT NULL,
    SKU                  VARCHAR(64)      NOT NULL,
    AddedAt              TEXT             NOT NULL,
    PRIMARY KEY (WishlistID, SKU),
    FOREIGN KEY (WishlistID) REFERENCES Wishlist(WishlistID) ON DELETE CASCADE,
    FOREIGN KEY (SKU) REFERENCES ProductVariant(SKU) ON DELETE CASCADE
);

CREATE TABLE CollectionProduct (
    CollectionID         INTEGER          NOT NULL,
    ProductID            INTEGER          NOT NULL,
    SortOrder            INTEGER          NOT NULL,
    PRIMARY KEY (CollectionID, ProductID),
    FOREIGN KEY (CollectionID) REFERENCES Collection(CollectionID) ON DELETE CASCADE,
    FOREIGN KEY (ProductID) REFERENCES Product(ProductID) ON DELETE CASCADE
);

CREATE TABLE LookbookItem (
    LookbookID           INTEGER          NOT NULL,
    SKU                  VARCHAR(64)      NOT NULL,
    DisplayOrder         INTEGER          NOT NULL,
    PRIMARY KEY (LookbookID, SKU),
    FOREIGN KEY (LookbookID) REFERENCES Lookbook(LookbookID) ON DELETE CASCADE,
    FOREIGN KEY (SKU) REFERENCES ProductVariant(SKU) ON DELETE CASCADE
);

CREATE TABLE StockReservation (
    ReservationID        INTEGER          NOT NULL,
    OrderID              INTEGER          NOT NULL,
    SKU                  VARCHAR(64)      NOT NULL,
    Quantity             INTEGER          NOT NULL,
    Kind                 VARCHAR(20)      NOT NULL,
    Status               VARCHAR(20)      NOT NULL,
    OperationKey         VARCHAR(100)     NOT NULL,
    ExpiresAt            TEXT             NOT NULL,
    PRIMARY KEY (ReservationID),
    FOREIGN KEY (OrderID) REFERENCES Orders(OrderID),
    FOREIGN KEY (SKU) REFERENCES ProductVariant(SKU),
    CHECK (Quantity > 0)
);

CREATE TABLE VoucherRedemption (
    RedemptionID         INTEGER          NOT NULL,
    CustomerID           INTEGER          NOT NULL,
    VoucherID            INTEGER          NOT NULL,
    OrderID              INTEGER          NOT NULL UNIQUE,
    DiscountApplied      DECIMAL(19, 0)   NOT NULL,
    RedeemedAt           TEXT             NOT NULL,
    PRIMARY KEY (RedemptionID),
    FOREIGN KEY (CustomerID) REFERENCES Customer(AccountID),
    FOREIGN KEY (VoucherID) REFERENCES Voucher(VoucherID),
    FOREIGN KEY (OrderID) REFERENCES Orders(OrderID)
);
