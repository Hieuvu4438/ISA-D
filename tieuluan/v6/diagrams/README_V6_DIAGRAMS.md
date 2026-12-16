# Atelier Fashion E-Commerce — V6 Enterprise Diagrams Suite (Unified + 5 Modules)

**Visual Paradigm Project:** [`AtelierFashion_V6.vpp`](../AtelierFashion_V6.vpp) (Visual Paradigm Community Edition 18.0, native editable UML & ERD elements, **100% Visual Paradigm default colors**: classic blue for UML Classes & Packages, classic orange for ERD Tables).

To support both **macro system comprehension** (whole-system architecture) and **chapter-level thesis presentation** (clean A4/A3 modular views), the V6 suite provides **24 native Visual Paradigm diagrams** derived from a single source of truth ([`domain_spec.py`](../../automation/v6/domain_spec.py)) with **zero box overlaps** and **zero edge-over-box collisions**:

---

## Part A — 4 Unified Whole-System Diagrams

| # | Visual Paradigm Diagram Name | PNG | SVG | PDF | Scale & Highlights |
|---|---|---|---|---|---|
| 1 | `V6 | 01 - Analysis Class Diagram` | [PNG](01-analysis-class-diagram.png) | [SVG](01-analysis-class-diagram.svg) | [PDF](01-analysis-class-diagram.pdf) | 63 classifiers, 68 rels · 4 abstract trees, 12 compositions, 4 aggregations, 1 reflexive `Category`, 2 association classes, 6 enums |
| 2 | `V6 | 02 - Design Class Diagram` | [PNG](02-design-class-diagram.png) | [SVG](02-design-class-diagram.svg) | [PDF](02-design-class-diagram.pdf) | 77 classifiers, 84 rels · 63 `<<ORM Persistable>>`, `<<valueObject>> Money`, 6 technical persistence classes, 3 `<<interface>>` + 4 `<<adapter>>` (`--▷`), stereotyped dependencies |
| 3 | `V6 | 03 - Data Model (ERD)` | [PNG](03-data-model-erd.png) | [SVG](03-data-model-erd.svg) | [PDF](03-data-model-erd.pdf) | 67 native orange `IDBTable` tables, 79 Crow's Foot FKs · 3NF, 4 Table-per-Subclass trees, 6 M:N junction tables, `PK`/`FK`/`U`/`N`, SQL types |
| 4 | `V6 | 04 - Layered Architecture Diagram` | [PNG](04-layer-diagram.png) | [SVG](04-layer-diagram.svg) | [PDF](04-layer-diagram.pdf) | 92 classes in 6 `<<layer>>` packages (`L1`–`L5`) · Strict downward deps, DIP (`L4 --▷ L3`), 0 outgoing deps from `domain` |

---

## Part B — 20 Modular Subsystem Diagrams (5 Modules × 4 Views)

Every module below is a clean, self-contained slice of the unified system (preserving boundary anchor entities so each diagram reads clearly on its own while staying 100% consistent with Part A):

### Module M1 — Identity, Access, CRM & Loyalty
*Scope:* `Account` (`Administrator`, `StaffMember`, `Customer`), `SessionToken`, `AuditEvent`, `Address`, `BodyProfile`, `LoyaltyAccount`, `LoyaltyTransaction`, `Wishlist`, `WishlistItem`, `Notification`, `SupportTicket`, `StaffRole`, `LoyaltyTier` + Auth/Engagement/Admin layers.
- **Analysis:** `V6 | M1 Analysis - Identity, Access, CRM & Loyalty` → [PNG](m1-01-analysis-identity.png) · [SVG](m1-01-analysis-identity.svg) · [PDF](m1-01-analysis-identity.pdf)
- **Design:** `V6 | M1 Design - Identity, Access, CRM & Loyalty` → [PNG](m1-02-design-identity.png) · [SVG](m1-02-design-identity.svg) · [PDF](m1-02-design-identity.pdf)
- **Data Model (ERD):** `V6 | M1 Data Model (ERD) - Identity, Access, CRM & Loyalty` → [PNG](m1-03-erd-identity.png) · [SVG](m1-03-erd-identity.svg) · [PDF](m1-03-erd-identity.pdf)
- **Layers:** `V6 | M1 Layered Architecture - Identity, Access, CRM & Loyalty` → [PNG](m1-04-layers-identity.png) · [SVG](m1-04-layers-identity.svg) · [PDF](m1-04-layers-identity.pdf)

### Module M2 — Catalogue, Merchandising & Sizing
*Scope:* `Category` (self-referencing hierarchy), `Collection`, `CollectionProduct`, `Lookbook`, `LookbookItem`, `Product` (`ApparelGarment`, `FootwearItem`, `FashionAccessory`), `ProductMedia`, `SizeChart`, `SizeMeasurement`, `ProductVariant` + Catalogue layers.
- **Analysis:** `V6 | M2 Analysis - Catalogue, Merchandising & Sizing` → [PNG](m2-01-analysis-catalogue.png) · [SVG](m2-01-analysis-catalogue.svg) · [PDF](m2-01-analysis-catalogue.pdf)
- **Design:** `V6 | M2 Design - Catalogue, Merchandising & Sizing` → [PNG](m2-02-design-catalogue.png) · [SVG](m2-02-design-catalogue.svg) · [PDF](m2-02-design-catalogue.pdf)
- **Data Model (ERD):** `V6 | M2 Data Model (ERD) - Catalogue, Merchandising & Sizing` → [PNG](m2-03-erd-catalogue.png) · [SVG](m2-03-erd-catalogue.svg) · [PDF](m2-03-erd-catalogue.pdf)
- **Layers:** `V6 | M2 Layered Architecture - Catalogue, Merchandising & Sizing` → [PNG](m2-04-layers-catalogue.png) · [SVG](m2-04-layers-catalogue.svg) · [PDF](m2-04-layers-catalogue.pdf)

### Module M3 — Inventory, Multi-Warehouse & Procurement
*Scope:* `Warehouse`, `InventoryBalance` *(AssociationClass / M:N)*, `StockReservation`, `StockMovement`, `Supplier`, `PurchaseOrder`, `PurchaseOrderLine` (anchored to `ProductVariant`, `Order`, `StaffMember`) + Warehouse/Inventory layers.
- **Analysis:** `V6 | M3 Analysis - Inventory, Multi-Warehouse & Procurement` → [PNG](m3-01-analysis-inventory.png) · [SVG](m3-01-analysis-inventory.svg) · [PDF](m3-01-analysis-inventory.pdf)
- **Design:** `V6 | M3 Design - Inventory, Multi-Warehouse & Procurement` → [PNG](m3-02-design-inventory.png) · [SVG](m3-02-design-inventory.svg) · [PDF](m3-02-design-inventory.pdf)
- **Data Model (ERD):** `V6 | M3 Data Model (ERD) - Inventory, Multi-Warehouse & Procurement` → [PNG](m3-03-erd-inventory.png) · [SVG](m3-03-erd-inventory.svg) · [PDF](m3-03-erd-inventory.pdf)
- **Layers:** `V6 | M3 Layered Architecture - Inventory, Multi-Warehouse & Procurement` → [PNG](m3-04-layers-inventory.png) · [SVG](m3-04-layers-inventory.svg) · [PDF](m3-04-layers-inventory.pdf)

### Module M4 — Cart, Checkout, Payment & Fulfilment
*Scope:* `Cart`, `CartLine`, `Voucher`, `VoucherRedemption` *(AssociationClass)*, `Order`/`Orders`, `OrderLine`, `AddressSnapshot`, `Payment` (`CardPayment`, `EWalletPayment`, `BankTransferPayment`, `CashOnDelivery`), `Carrier`, `Shipment`, `TrackingEvent`, `OutboxCommand`, `InboxEvent`, `IPaymentGateway`/`ICarrierGateway` adapters + Cart/Checkout/Payment/Fulfilment layers.
- **Analysis:** `V6 | M4 Analysis - Cart, Checkout, Payment & Fulfilment` → [PNG](m4-01-analysis-commerce.png) · [SVG](m4-01-analysis-commerce.svg) · [PDF](m4-01-analysis-commerce.pdf)
- **Design:** `V6 | M4 Design - Cart, Checkout, Payment & Fulfilment` → [PNG](m4-02-design-commerce.png) · [SVG](m4-02-design-commerce.svg) · [PDF](m4-02-design-commerce.pdf)
- **Data Model (ERD):** `V6 | M4 Data Model (ERD) - Cart, Checkout, Payment & Fulfilment` → [PNG](m4-03-erd-commerce.png) · [SVG](m4-03-erd-commerce.svg) · [PDF](m4-03-erd-commerce.pdf)
- **Layers:** `V6 | M4 Layered Architecture - Cart, Checkout, Payment & Fulfilment` → [PNG](m4-04-layers-commerce.png) · [SVG](m4-04-layers-commerce.svg) · [PDF](m4-04-layers-commerce.pdf)

### Module M5 — After-Sales, Reverse Logistics & AI Advisory
*Scope:* `ReturnRequest`, `ReturnLine`, `Inspection`, `ReturnRemedy` (`RefundRemedy`, `ExchangeRemedy`, `StoreCreditRemedy`), `RefundAllocation`, `Review`, `PolicyDocument`, `PolicyCitation`, `AdviceSession`, `SearchIndex`, `ProductEmbedding`, `EvaluationRun`, `AIFeedback`, `IMultimodalEncoder`/`ClipWhisperAdapter` + After-Sales & AI Advisory layers.
- **Analysis:** `V6 | M5 Analysis - After-Sales, Reverse Logistics & AI Advisory` → [PNG](m5-01-analysis-aftersales-ai.png) · [SVG](m5-01-analysis-aftersales-ai.svg) · [PDF](m5-01-analysis-aftersales-ai.pdf)
- **Design:** `V6 | M5 Design - After-Sales, Reverse Logistics & AI Advisory` → [PNG](m5-02-design-aftersales-ai.png) · [SVG](m5-02-design-aftersales-ai.svg) · [PDF](m5-02-design-aftersales-ai.pdf)
- **Data Model (ERD):** `V6 | M5 Data Model (ERD) - After-Sales, Reverse Logistics & AI Advisory` → [PNG](m5-03-erd-aftersales-ai.png) · [SVG](m5-03-erd-aftersales-ai.svg) · [PDF](m5-03-erd-aftersales-ai.pdf)
- **Layers:** `V6 | M5 Layered Architecture - After-Sales, Reverse Logistics & AI Advisory` → [PNG](m5-04-layers-aftersales-ai.png) · [SVG](m5-04-layers-aftersales-ai.svg) · [PDF](m5-04-layers-aftersales-ai.pdf)
