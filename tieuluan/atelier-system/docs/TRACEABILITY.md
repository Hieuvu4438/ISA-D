# V2 specification → source → evidence

The implementation follows the author's Atelier Fashion V2 baseline. Tests use synthetic fixtures, not customer records. The OpenAPI export provides request/response schemas; routes below use the `/api` prefix.

| Requirement | Backend implementation | Frontend | Evidence / limit |
|---|---|---|---|
| FR01 | products, exact same-variant filters | Store, ProductPage | Catalogue filter API test and desktop/mobile browser |
| FR02 | auth, addresses, account, MFA | LoginPage, AccountPage | Ownership, snapshot, CSRF tests; TOTP code provided |
| FR03 | update_cart, cart_revision | CartPage | No-reservation/stale-revision test |
| FR04 | quote, checkout, fingerprint | CheckoutPage | Changed-consent and idempotence tests; browser checkout |
| FR05 | checkout, Inventory lock, Reservation | CheckoutPage | Last-unit concurrent test; multiline rollback |
| FR06 | payment outbox, MockPayment, StripePayment | OrderPage | Mock browser capture; Stripe adapter requires key |
| FR07 | raw signature, InboxEvent, apply_payment_event | OrderPage, FinancePage | Signed synthetic webhook, duplicate, wrong-amount and late-capture tests |
| FR08 | owned_order, separate status records | OrdersPage, OrderPage | Cross-customer denial; browser status |
| FR09 | cancel_order, transition version/locks | OrderPage, StaffOrders | Cancellation/refund; packing blocks cancellation |
| FR10 | request_return, per-unit ordinals, window | OrderPage | Quantity cap, 14-day window, price restriction tests |
| FR11 | save_product, immutable SKU identity, chart version | CataloguePage | Complete source, Pydantic and DB constraints; snapshot regression |
| FR12 | stock_change, StockMovement uniqueness | InventoryPage | Receipt replay and negative-stock tests |
| FR13 | pack, scan equality, shipment before consume | StaffOrders | Packing/wrong SKU tests; browser dispatch/delivery |
| FR14 | carrier inbox, apply_carrier_event, authorised closure | StaffOrders | Non-delivery evidence, old-event protection, physical restock cap tests |
| FR15 | inspect_return, allocate_exchange, exchange dispatch | StaffReturns | Saleable-only restock, duplicate receipt, exchange/unavailable-choice tests |
| FR16 | refund_commit, refund_return, unit_net | StaffReturns, FinancePage | Refund replay, exact allocation and full compensation tests; real provider untested |
| FR17 | event-time reports, Asia/Bangkok | ReportsPage, CSV export | Cash/order/refund separation test and browser report |
| FR18 | require, ownership, revocation, AuditEvent | Guard, AccessPage | Role denial, public escalation rejection, session revocation tests |
| FR19 | notify outbox, Notification, SMTP adapter | AccountPage | End-to-end workflows exercise notices; SMTP needs configuration |
| FR20 | purchased delivered product check, Review | OrderPage, moderation | Delivered review and publication test |
| AI01 | catalogue TF–IDF/LSA/hybrid/neural | Store smart search | Local relevance fixture retained separately; live filter/OOV checks and benchmark |
| AI02 | transcribe, PhoWhisper adapter | Audio upload → editable transcript → confirmed query | Code complete; model download/quality benchmark not executed |
| AI03 | image_search, CLIP | Validated image upload and result grid | Invalid file check; neural model benchmark not executed |
| AI04 | recommend, seed/availability filtering | ProductPage | Recommendation exclusion/filter checks |
| AI05 | approved evidence retrieval, optional LLM | HelpPage | Grounded passage/handoff test; hosted generation unconfigured |

NFR01 has a limited local microbenchmark only. NFR02 availability and NFR07 recovery targets require production monitoring/drills. NFR03/09 have selected transaction/audit tests. NFR04/05 have implemented controls and synthetic negative tests, not a full penetration/privacy audit. NFR06 has responsive/browser/label checks, not WCAG certification. NFR08 has separated adapters and versioned catalogue/index metadata.
