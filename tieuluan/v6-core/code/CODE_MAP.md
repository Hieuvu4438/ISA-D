# CODE_MAP.md — Oral Defense Quick-Lookup Index (V6 Core Edition)

> Purpose: When the lecturer asks *"Where is class X, table Y, or business rule BRxx implemented in code?"*, jump directly using the tables below.

## 1. UML Design Class -> Source File & Symbol
| UML Design Class / Stereotype | Layer | Exact File | Key Methods / Invariants |
|---|---|---|---|
| `Account` (`abstract`) -> `Customer`, `StaffMember`, `Administrator` | L5b | `src/atelier/domain/identity.py` | `verify_password()`, `verify_totp()`, polymorphic `get_role_scope()` |
| `Address`, `SessionToken` | L5b | `src/atelier/domain/identity.py` | `SessionToken.is_expired()` |
| `Product` (`abstract`) -> `ApparelGarment`, `FootwearItem`, `FashionAccessory` | L5b | `src/atelier/domain/catalogue.py` | `is_eligible_for_sale()`, polymorphic `describe_care_guide()` |
| `Category`, `Collection`, `SizeChart`, `SizeMeasurement`, `ProductVariant` | L5b | `src/atelier/domain/catalogue.py` | `SizeChart.match_size()` |
| `Warehouse`, `InventoryBalance` (AC), `StockReservation` | L5b | `src/atelier/domain/inventory.py` | `available_qty()`, `reserve()`, `release()`, `consume()`, `restock_saleable()` |
| `Cart`, `CartLine`, `Voucher`, `VoucherRedemption` (AC) | L5b | `src/atelier/domain/commerce.py` | `Cart.subtotal()`, `Voucher.compute_discount()` |
| `Order`, `OrderLine` | L5b | `src/atelier/domain/commerce.py` | State machine: `mark_paid()`, `start_packing()`, `mark_shipped()`, `mark_delivered()`, `cancel()`, `expire()` |
| `Money` (`<<valueObject>>`), `AddressSnapshot` | L5b | `src/atelier/domain/value_objects.py` | Immutable `add()`, `subtract()`, `multiply()`, currency-safe comparisons |
| `Payment` (`abstract`) -> `CardPayment`, `EWalletPayment`, `CashOnDelivery` | L5b | `src/atelier/domain/payment_fulfilment.py` | `mark_captured()`, `mark_compensated()`, polymorphic `payment_channel_code()` |
| `Shipment`, `TrackingEvent` | L5b | `src/atelier/domain/payment_fulfilment.py` | Carrier tracking lifecycle |
| `ReturnRequest`, `ReturnLine`, `Inspection`, `ReturnRemedy` (`abstract`) -> `RefundRemedy`, `ExchangeRemedy` | L5b | `src/atelier/domain/aftersales_ai.py` | `Inspection.damaged_qty()`, polymorphic `remedy_summary()` |
| `Review`, `PolicyDocument`, `SearchIndex`, `OutboxCommand` | L5b | `src/atelier/domain/aftersales_ai.py` | Verified review rating bounds `[1..5]`, Outbox command |
| `OrderStatus`, `PaymentStatus`, `ReturnStatus`, `StaffRole` (`<<enumeration>>`) | L5b | `src/atelier/domain/enums.py` | Strongly-typed enums matching UML & ERD |

## 2. Layered Architecture (6 Columns) -> Source Files
| Col | L1 Controller (`presentation/controller/controllers.py`) | L2 Service (`application/service/`) | L3 Port (`application/port/`) | L4 Adapter (`infrastructure/adapter/`) |
|---|---|---|---|---|
| 1 | `AuthController` | `AuthAccountService` (`auth_account_service.py`) | `IAccountRepository` | `SqlAccountRepository` |
| 2 | `CatalogueController` | `CatalogueMerchandisingService` (`catalogue_merchandising_service.py`) | `ICatalogueRepository` | `SqlCatalogueRepository` |
| 3 | `CheckoutController` | `CheckoutOrderService` (`checkout_order_service.py`) | `ICartOrderRepository` + `IUnitOfWork` | `SqlCartOrderRepository` + `SqlAlchemyUnitOfWork` |
| 4 | `PaymentWebhookController` | `PaymentReconciliationService` (`payment_reconciliation_service.py`) | `IPaymentGateway` | `StripePaymentAdapter` / `VnPayGatewayAdapter` |
| 5 | `AfterSalesController` | `ReturnRemedyService` (`return_remedy_service.py`) | `ICartOrderRepository` + `IPaymentGateway` | `SqlCartOrderRepository` + `StripePaymentAdapter` |
| 6 | `AIAdvisorController` | `AIDiscoveryAdviceService` (`ai_discovery_advice_service.py`) | `IMultimodalSearchEngine` | `ClipWhisperAdapter` |

## 3. Business Rules (BR01–BR15) -> Code & Automated Tests
| Rule | Description | Implementation | Verified By Test |
|---|---|---|---|
| **BR01** | Idempotent order placement via `(customer_id, request_key)` | `CheckoutOrderService.place_order_atomic()` | `test_br01_idempotency_...` |
| **BR02** | Server-side quote hash consent (`StaleQuoteError` / 409) | `CheckoutOrderService.build_quote()` + `place_order_atomic()` | `test_br01_idempotency_...` |
| **BR03** | Deterministic sorted SKU locking & oversell prevention | `CheckoutOrderService.place_order_atomic()` + `InventoryBalance.reserve()` + SQL `CHECK (Reserved <= OnHand)` | `test_br01_...` & `test_inventory_check_constraint_...` |
| **BR04** | 15-minute stock hold expiry & automatic release | `CheckoutOrderService.expire_unpaid_holds()` | `test_br04_hold_expiry_...` |
| **BR05** | Single-use voucher validation, min-order & atomic redemption | `Voucher.compute_discount()` + `CheckoutOrderService.build_quote()` | `test_voucher_and_inspection_invariants` |
| **BR06** | Controlled order cancellation + hold release + refund outbox | `CheckoutOrderService.cancel_order()` + `Order.cancel()` | `test_order_state_machine_...` |
| **BR07** | Signed webhook HMAC verification before state mutation | `StripePaymentAdapter.verify_webhook()` + `PaymentReconciliationService.apply_verified_webhook()` | `test_br04_hold_expiry_...` |
| **BR08** | Late payment capture on `Expired` order -> compensating refund, never revive | `PaymentReconciliationService.apply_verified_webhook()` | `test_br04_hold_expiry_...` |
| **BR09** | 14-day post-delivery return window | `ReturnRemedyService.submit_return()` | `test_br09_to_br15_...` |
| **BR10** | Physical warehouse inspection: only `saleable_qty` restocked | `Inspection` + `ReturnRemedyService.inspect_return()` | `test_br09_to_br15_...` |
| **BR11** | Equal-price SKU exchange after inspection | `ReturnRemedyService.allocate_exchange()` | `test_br09_to_br15_...` |
| **BR12** | Cumulative refund capped by net paid (`subtotal - discount`) | `ReturnRemedyService.commit_refund()` | `test_br09_to_br15_...` |
| **BR13** | Verified-buyer review bound to Delivered `OrderLine` | `ReturnRemedyService.submit_verified_review()` | `test_br09_to_br15_...` |
| **BR14** | Multimodal AI search strictly filtered to live eligible SKUs | `AIDiscoveryAdviceService.hybrid_search()` | `test_br09_to_br15_...` |
| **BR15** | Grounded policy RAG with citations or human CS handoff | `AIDiscoveryAdviceService.answer_policy_question()` + `ClipWhisperAdapter.answer_grounded()` | `test_br09_to_br15_...` |
| **ARCH** | Clean Architecture dependency rules (L5b 0 outward deps; L1 never bypasses L2) | AST inspection over all `.py` files | `tests/test_architecture_rules.py` |
| **ERD** | Exact 42-table 3NF SQLite DDL with `PRAGMA foreign_keys = ON` | `database/schema.sql` | `tests/test_schema_erd.py` |
