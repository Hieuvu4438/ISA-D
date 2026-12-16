# Atelier Fashion E-Commerce — V6 Core Thesis Edition (Python Reference Implementation)

Clean, zero-dependency Python 3.11+ implementation directly derived from the Visual Paradigm **V6 Core** diagrams (`../diagrams/AtelierFashion_V6_Core.vpp`) and backed by the 1-to-1 **42-table 3NF SQLite DDL** (`database/schema.sql`).

## 5-Layer Clean / Hexagonal Architecture
| Layer | Package | Responsibility | Allowed Dependencies |
|---|---|---|---|
| **L1 Presentation** | `src/atelier/presentation/controller/` | 6 Controllers (`Auth`, `Catalogue`, `Checkout`, `PaymentWebhook`, `AfterSales`, `AIAdvisor`) | L2 Services + L5a DTOs + L5b Domain types |
| **L2 Application Services** | `src/atelier/application/service/` | 6 Use-Case Services enforcing **BR01–BR15** | L3 Ports + L5a DTOs + L5b Domain |
| **L3 Application Ports** | `src/atelier/application/port/` | 6 `<<interface>>` Ports (`IAccountRepository`, `ICatalogueRepository`, `ICartOrderRepository`, `IUnitOfWork`, `IPaymentGateway`, `IMultimodalSearchEngine`) | L5a DTOs + L5b Domain |
| **L4 Infrastructure Adapters** | `src/atelier/infrastructure/adapter/` | Real SQLite Repositories, `SqlAlchemyUnitOfWork`, `StripePaymentAdapter`, `VnPayGatewayAdapter`, `ClipWhisperAdapter` | L3 Ports + L5a DTOs + L5b Domain + `sqlite3` |
| **L5a Application DTOs** | `src/atelier/application/dto/` | `Principal`, `CheckoutQuoteDTO`, `PlaceOrderCommand`, `SearchQueryDTO`, `AdviceResponseDTO` | L5b Domain only |
| **L5b Core Domain Model** | `src/atelier/domain/` | 4 Polymorphic Hierarchies (`Account`, `Product`, `Payment`, `ReturnRemedy`), Value Objects (`Money`, `AddressSnapshot`), Entities, Enums | **ZERO outgoing layer dependencies** (verified by AST test!) |

## Quick Start
```powershell
cd D:\PROJECTS\ISA-D\tieuluan\v6-core\code
python -m pytest -v
python run_demo.py
```

For fast oral-defense lookup (mapping every UML Class, ERD Table, and BR01–BR15 directly to source files), see [`CODE_MAP.md`](CODE_MAP.md).
