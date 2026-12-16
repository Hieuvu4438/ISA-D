# Atelier Fashion E-Commerce — V6 Enterprise Diagrams Suite

**Visual Paradigm Project:** [`AtelierFashion_V6.vpp`](../AtelierFashion_V6.vpp) (Visual Paradigm Community Edition 18.0, native editable UML & ERD elements)

All four core architectural diagrams have been completely redesigned from first principles as **unified, whole-system diagrams** (non-fragmented, covering 100% of the Atelier Fashion E-Commerce enterprise domain), engineered with two-pass native Visual Paradigm size measurement and obstacle-avoiding orthogonal channel routing (**zero box overlaps, zero edge-over-box collisions, arc line jumps on crossings**).

## 1. Unified Analysis Class Diagram (`V6 | 01 - Analysis Class Diagram`)
- **Deliverables:** [`01-analysis-class-diagram.png`](01-analysis-class-diagram.png) · [`01-analysis-class-diagram.svg`](01-analysis-class-diagram.svg) · [`01-analysis-class-diagram.pdf`](01-analysis-class-diagram.pdf)
- **Scope:** **63 classifiers** (57 conceptual business classes + 6 domain `<<enumeration>>`s) and **68 semantic relationships** — strictly free of database foreign keys and technical plumbing (`SessionToken`, `Outbox`, `Inbox`).
- **Complete ISA-D / UML 2.5 Coverage:**
  - **4 Abstract Classes & 4 Generalization Hierarchies (`──▷`):**
    1. `Account` *(abstract)* ← `Administrator`, `StaffMember`, `Customer`
    2. `Product` *(abstract)* ← `ApparelGarment`, `FootwearItem`, `FashionAccessory`
    3. `Payment` *(abstract)* ← `CardPayment`, `EWalletPayment`, `BankTransferPayment`, `CashOnDelivery`
    4. `ReturnRemedy` *(abstract)* ← `RefundRemedy`, `ExchangeRemedy`, `StoreCreditRemedy`
  - **12 Compositions (`◆──`):** `Product◆ProductVariant`, `Product◆ProductMedia`, `SizeChart◆SizeMeasurement`, `PurchaseOrder◆PurchaseOrderLine`, `LoyaltyAccount◆LoyaltyTransaction`, `Cart◆CartLine`, `Order◆OrderLine`, `Order◆AddressSnapshot`, `Shipment◆TrackingEvent`, `ReturnRequest◆ReturnLine`, `ReturnLine◆Inspection`, `RefundRemedy◆RefundAllocation`.
  - **4 Aggregations (`◇──`):** `Category◇Product`, `Collection◇Product`, `Lookbook◇ProductVariant`, `Wishlist◇ProductVariant`.
  - **1 Reflexive (Self) Association:** `Category` (`parent 0..1` ↔ `0..* subcategories`).
  - **2 Association Classes (`- - -`):** `InventoryBalance` (on `ProductVariant` ↔ `Warehouse`) and `VoucherRedemption` (on `Customer` ↔ `Voucher`).
  - **6 Domain Enumerations (`<<enumeration>>`):** `OrderStatus`, `PaymentStatus`, `ReturnStatus`, `ShipmentStatus`, `StaffRole`, `LoyaltyTier`.
  - **Enterprise Fashion Enhancements:** Multi-warehouse inventory, suppliers & purchase orders, seasonal collections & lookbooks, garment polymorphism, structured size charts & customer body profiles, tiered loyalty & wishlists, vouchers & redemptions, multi-method Vietnam/luxury payments, carrier tracking, physical return inspections, equal-price exchanges, store credit, ordinal refund allocations, verified fit reviews, support tickets, and AI policy advice & search feedback.

## 2. Unified Design Class Diagram (`V6 | 02 - Design Class Diagram`)
- **Deliverables:** [`02-design-class-diagram.png`](02-design-class-diagram.png) · [`02-design-class-diagram.svg`](02-design-class-diagram.svg) · [`02-design-class-diagram.pdf`](02-design-class-diagram.pdf)
- **Scope:** **77 classifiers** (63 `<<ORM Persistable>>` entities + 1 `<<valueObject>> Money` + 3 `<<interface>>` gateway contracts + 4 `<<adapter>>` implementations + 6 `<<enumeration>>`s) and **84 relationships**.
- **Design-Level Rigor:**
  - Full UML visibility (`-` attributes, `+` operations), concrete platform types (`long`, `String`, `int`, `Decimal`, `Money`, `Timestamp`, `boolean`, `List<T>`, `Map<K,V>`), typed parameters and return types.
  - Abstract operations (`{abstract}`) overridden polymorphically in concrete subclasses (`displayName()`, `specifications()`, `paymentChannel()`, `execute()`).
  - Design-phase technical persistence entities added: `SessionToken`, `AuditEvent`, `OutboxCommand`, `InboxEvent`, `ProductEmbedding`, `EvaluationRun`.
  - Design pattern **Interfaces & Realizations (`- - ▷`)**: `IPaymentGateway` ◁-- `StripePaymentAdapter`, `VnPayGatewayAdapter`; `ICarrierGateway` ◁-- `GhnCarrierAdapter`; `IMultimodalEncoder` ◁-- `ClipWhisperAdapter`.
  - Stereotyped **Dependencies (`- - >`)**: `<<use>>`, `<<dispatch>>`, `<<reconcile>>`.

## 3. Unified Data Model / Physical 3NF ERD (`V6 | 03 - Data Model (ERD)`)
- **Deliverables:** [`03-data-model-erd.png`](03-data-model-erd.png) · [`03-data-model-erd.svg`](03-data-model-erd.svg) · [`03-data-model-erd.pdf`](03-data-model-erd.pdf)
- **Scope:** **67 native orange Visual Paradigm `IDBTable` entities** and **79 Crow's Foot foreign key relationships** (100% 1-to-1 mapped from every `<<ORM Persistable>>` class in Diagram 2, normalized to 3NF).
- **Physical Database Modeling Standards:**
  - **Table-per-Subclass Inheritance Strategy:** All 4 inheritance trees (`Account`, `Product`, `Payment`, `ReturnRemedy`) mapped with shared PK=FK solid identifying `1 -> 0..1` subtype relationships.
  - **M:N Resolution via 3NF Junction Tables (Composite PKs):** `CollectionProduct`, `LookbookItem`, `WishlistItem`, `InventoryBalance`, `VoucherRedemption`, `PolicyCitation`.
  - **SQL Safe Naming & Physical Types:** `Orders` (avoids SQL keyword `ORDER`), `bigint(19)`, `varchar(n)`, `decimal(19, 0)`, `integer(10)`, `timestamp`, `bit`.
  - **Full Constraint Notation:** Gold PK keys, green FK icons, red `U` unique constraints, grey `N` nullable flags, solid identifying vs. dashed non-identifying IE/Crow's Foot connectors, and reflexive `Category.ParentCategoryID`.

## 4. Unified Layered Architecture Diagram (`V6 | 04 - Layered Architecture Diagram`)
- **Deliverables:** [`04-layer-diagram.png`](04-layer-diagram.png) · [`04-layer-diagram.svg`](04-layer-diagram.svg) · [`04-layer-diagram.pdf`](04-layer-diagram.pdf)
- **Scope:** **92 classes across 6 native UML `<<layer>>` packages** and **65 clean architectural connectors** implementing 5-Layer Clean/Hexagonal Architecture:
  1. **`L1 | presentation.controller`** (11 typed REST/API Controllers)
  2. **`L2 | application.service`** (11 Application Services & Outbox/Inbox Coordinator)
  3. **`L3 | application.port`** (11 `<<interface>>` Repository & External Gateway Contracts)
  4. **`L4 | infrastructure.adapter`** (11 Concrete SQL Repositories & Provider Adapters realizing L3 via `--▷`)
  5. **`L5a | application.dto`** (8 Runtime `<<DTO>>` / Command / Principal contracts)
  6. **`L5b | domain`** (40 Core `<<ORM Persistable>>` Domain Entities & `Money` Value Object with 4 internal inheritance trees and **zero outgoing dependencies**)
- **Architectural Invariants Verified:** Strictly downward dependencies (`L1 -> L2 -> L3`), Dependency Inversion (`L4 --▷ L3`), zero controller-to-repository bypasses, zero circular dependencies, and zero outgoing dependencies from `domain`.

## How to Open & Edit in Visual Paradigm
1. Open `D:\PROJECTS\ISA-D\tieuluan\diagrams\AtelierFashion_V6.vpp` in **Visual Paradigm Community Edition 18.0**.
2. In **Diagram Navigator**, open the 4 diagrams prefixed with **`V6 |`**:
   - `V6 | 01 - Analysis Class Diagram`
   - `V6 | 02 - Design Class Diagram`
   - `V6 | 03 - Data Model (ERD)`
   - `V6 | 04 - Layered Architecture Diagram`
3. All earlier V5 diagrams remain preserved in the same project for full backward traceability.
