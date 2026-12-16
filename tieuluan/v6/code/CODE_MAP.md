# CODE_MAP.md — Oral Defense Quick-Lookup Index (V6 Enterprise Full Edition)

## 1. 11 Aligned Columns (`V6 | 04 - Layered Architecture Diagram`) -> Source Files
| Col | L1 Controller (`presentation/controller/controllers.py`) | L2 Service (`application/service/`) | L3 Port (`application/port/`) | L4 Adapter (`infrastructure/adapter/`) |
|---|---|---|---|---|
| 1 | `AuthController` | `AuthAccountService` (`auth_account_service.py`) | `IAccountRepository` | `SqlAccountRepository` |
| 2 | `CatalogueController` | `CatalogueMerchandisingService` (`catalogue_merchandising_service.py`) | `ICatalogueRepository` | `SqlCatalogueRepository` |
| 3 | `CartController` | `CartPricingService` (`enterprise_services.py`) | `ICartOrderRepository` | `SqlCartOrderRepository` |
| 4 | `CheckoutController` | `CheckoutOrderService` (`checkout_order_service.py`) | `IUnitOfWork` | `SqlAlchemyUnitOfWork` |
| 5 | `PaymentWebhookController` | `PaymentReconciliationService` (`payment_reconciliation_service.py`) | `IPaymentGateway` | `StripePaymentAdapter` / `VnPayGatewayAdapter` |
| 6 | `WarehouseController` | `InventoryProcurementService` (`enterprise_services.py`) | `IInventoryRepository` | `SqlInventoryRepository` |
| 7 | `FulfilmentController` | `FulfilmentCarrierService` (`enterprise_services.py`) | `ICarrierGateway` | `GhnCarrierAdapter` |
| 8 | `AfterSalesController` | `ReturnRemedyService` (`return_remedy_service.py`) | `IReturnRefundRepository` | `SqlReturnRefundRepository` |
| 9 | `EngagementController` | `LoyaltySupportService` (`enterprise_services.py`) | `IEngagementRepository` | `SqlEngagementRepository` |
| 10 | `AIAdvisorController` | `AIDiscoveryAdviceService` (`ai_discovery_advice_service.py`) | `IMultimodalSearchEngine` | `ClipWhisperAdapter` |
| 11 | `AdminReportController` | `OutboxAdminService` (`enterprise_services.py`) | `INotificationAuditPort` | `SqlNotificationAuditAdapter` |

## 2. Enterprise Extensions Beyond Core Edition
| Module | Enterprise Domain Classes (`domain/enterprise.py` & `domain/enums.py`) | SQLite 3NF Tables (`database/schema.sql`) |
|---|---|---|
| **M1 Identity & Engagement** | `BodyProfile`, `LoyaltyAccount`, `LoyaltyTransaction`, `Wishlist`, `Notification`, `SupportTicket`, `LoyaltyTier` | `BodyProfile`, `LoyaltyAccount`, `LoyaltyTransaction`, `Wishlist`, `WishlistItem`, `Notification`, `SupportTicket` |
| **M2 Fashion Catalogue** | `Lookbook`, `ProductMedia` | `Lookbook`, `LookbookItem`, `ProductMedia` |
| **M3 Inventory & Procurement** | `Supplier`, `PurchaseOrder`, `PurchaseOrderLine`, `StockMovement` | `Supplier`, `PurchaseOrder`, `PurchaseOrderLine`, `StockMovement` |
| **M4 Commerce & Carrier** | `BankTransferPayment`, `Carrier`, `ShipmentStatus` | `BankTransferPayment`, `Carrier`, `Shipment.CarrierID` |
| **M5 After-Sales, AI & Ops** | `StoreCreditRemedy`, `RefundAllocation`, `AdviceSession`, `AIFeedback`, `ProductEmbedding`, `EvaluationRun`, `InboxEvent`, `AuditEvent` | `StoreCreditRemedy`, `RefundAllocation`, `AdviceSession`, `PolicyCitation`, `AIFeedback`, `ProductEmbedding`, `EvaluationRun`, `InboxEvent`, `AuditEvent` |

## 3. Automated Verification Suite
- `tests/test_architecture_rules.py`: Static AST verification across all `.py` files proving zero layer violations.
- `tests/test_schema_erd.py`: Loads all **67 tables** from `database/schema.sql` with `PRAGMA foreign_keys = ON`.
- `tests/test_enterprise_flows.py`: Full end-to-end Procurement -> Goods Receipt -> Wishlist -> Checkout -> Payment Webhook -> Packing -> Carrier Dispatch -> Signed Carrier Callback + `InboxEvent` Dedup -> Loyalty Gold Upgrade -> Support Ticket -> RBAC Report -> Outbox Batch -> Polymorphic Subclasses.
