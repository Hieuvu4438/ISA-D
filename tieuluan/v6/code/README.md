# Atelier Fashion E-Commerce — V6 Enterprise Full Edition (Python Reference Implementation)

Full-scale, zero-dependency Python 3.11+ implementation directly derived from the Visual Paradigm **V6 Enterprise** diagrams (`../diagrams/AtelierFashion_V6.vpp` — 4 unified + 20 modular + 12 behavioral diagrams) and backed by the 1-to-1 **67-table 3NF SQLite DDL** (`database/schema.sql`).

## 11-Column × 5-Layer Clean / Hexagonal Architecture
- **L1 Presentation (`src/atelier/presentation/controller/controllers.py`)**: 11 Controllers (`Auth`, `Catalogue`, `Cart`, `Checkout`, `PaymentWebhook`, `Warehouse`, `Fulfilment`, `AfterSales`, `Engagement`, `AIAdvisor`, `AdminReport`).
- **L2 Application Services (`src/atelier/application/service/`)**: 11 Services enforcing **BR01–BR15** plus Procurement POs, Carrier Dispatch/Callbacks, Loyalty Tiers, Support Tickets, Outbox/Inbox Workers, and Governance Audit.
- **L3 Application Ports (`src/atelier/application/port/`)**: 11 `<<interface>>` Ports enforcing Dependency Inversion.
- **L4 Infrastructure Adapters (`src/atelier/infrastructure/adapter/`)**: 11 concrete SQLite & provider adapters (`StripePaymentAdapter`, `VnPayGatewayAdapter`, `GhnCarrierAdapter`, `ClipWhisperAdapter`, etc.).
- **L5a DTOs (`src/atelier/application/dto/contracts.py`)**: All 8 immutable runtime DTOs/Commands.
- **L5b Core Domain (`src/atelier/domain/`)**: 6 Enumerations, 4 Polymorphic Hierarchies (`Account`, `Product`, `Payment` incl. `BankTransferPayment`, `ReturnRemedy` incl. `StoreCreditRemedy`), and all Enterprise Domain Entities with **ZERO outgoing layer dependencies** (verified statically via Python AST tests).

## Quick Start
```powershell
cd D:\PROJECTS\ISA-D\tieuluan\v6\code
python -m pytest -v
python run_demo.py
```

For fast oral-defense lookup, see [`CODE_MAP.md`](CODE_MAP.md).
