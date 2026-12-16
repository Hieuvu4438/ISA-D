# Atelier Fashion V6 Core Thesis Edition — Visual Paradigm Diagrams (36 Diagrams)

- **Native Visual Paradigm Project:** `AtelierFashion_V6_Core.vpp` (100% VP default colors: classic blue UML, classic orange ERD; zero-overlap orthogonal routing).

## 1. Four Unified Core Whole-System Diagrams
1. `core-01-analysis-class-diagram` — Core Analysis Class Diagram (43 classifiers: 39 domain classes + 4 enums, 4 inheritance trees, 2 association classes)
2. `core-02-design-class-diagram` — Core Design Class Diagram (51 classifiers: ORM Persistable entities, `Money` VO, 2 Port interfaces, 3 Concrete Adapters)
3. `core-03-data-model-erd` — Core Physical 3NF Data Model (ERD) (42 orange relational tables matching `../code/database/schema.sql` 1-to-1)
4. `core-04-layer-diagram` — Core 5-Layer Clean/Hexagonal Architecture (6 aligned columns × 5 layers)

## 2. Twenty Core Modular Subsystem Diagrams (M1–M5 × 4 Views)
- **M1 Identity, Access & Addresses:** `core-m1-01-analysis-identity`, `core-m1-02-design-identity`, `core-m1-03-erd-identity`, `core-m1-04-layers-identity`
- **M2 Fashion Catalogue & Sizing:** `core-m2-01-analysis-catalogue`, `core-m2-02-design-catalogue`, `core-m2-03-erd-catalogue`, `core-m2-04-layers-catalogue`
- **M3 Inventory & Atomic Stock Holds:** `core-m3-01-analysis-inventory`, `core-m3-02-design-inventory`, `core-m3-03-erd-inventory`, `core-m3-04-layers-inventory`
- **M4 Cart, Checkout, Payment & Shipment:** `core-m4-01-analysis-commerce`, `core-m4-02-design-commerce`, `core-m4-03-erd-commerce`, `core-m4-04-layers-commerce`
- **M5 Returns, Reviews & AI Discovery:** `core-m5-01-analysis-aftersales-ai`, `core-m5-02-design-aftersales-ai`, `core-m5-03-erd-aftersales-ai`, `core-m5-04-layers-aftersales-ai`

## 3. Twelve Behavioral & System Architecture Diagrams
5. `05-context-diagram` — System Context Diagram
6. `06-use-case-general` — General Use Case Diagram
7. `07-use-case-customer-ai` — Detailed Customer Shopping & AI Discovery Use Case (`<<Include>>` / `<<Extend>>`)
8. `08-activity-checkout` — Swimlane Activity: Checkout & Atomic Stock Reservation
9. `09-activity-return-remedy` — Swimlane Activity: Return Inspection, Exchange & Refund
10. `10-state-order-payment` — Order Fulfilment Lifecycle State Machine
11. `11-sequence-checkout` — Sequence: UC04 Checkout & Atomic Order Placement
12. `12-sequence-payment-webhook` — Sequence: UC05 Payment Reconciliation & Late-Capture Compensation
13. `13-sequence-return-refund` — Sequence: UC13–UC14 Return Inspection, Exchange & Refund
14. `14-sequence-ai-discovery` — Sequence: UC19–UC21 Multimodal AI Search & Grounded RAG Advice
15. `15-component-diagram` — Component Architecture Diagram
16. `16-deployment-diagram` — Deployment Topology Diagram
