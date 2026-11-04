# Architecture and data boundaries

```mermaid
flowchart LR
  UI[React customer and staff UI] -->|same origin /api| API[FastAPI application]
  API --> DB[(PostgreSQL / SQLite demo)]
  DB --> Worker[Inbox/outbox worker]
  Worker --> Payment[Payment adapter]
  Worker --> Carrier[Carrier adapter]
  Worker --> Notice[In-app / SMTP notices]
  Payment -->|signed webhook| API
  Carrier -->|signed webhook| API
  API --> AI[Read-only catalogue AI]
  AI --> Optional[Optional encoders / LLM]
```

The frontend never sets paid/delivered flags directly. Development simulation endpoints generate clearly labelled inbox events after ownership or staff permission checks. They are unavailable in production.

`services.py` owns business transactions. `worker.py` commits leases, releases DB transactions, calls adapters, then persists the result. Inbox events use savepoints so a failed handler cannot leave partial stock/payment state. Duplicate provider deliveries and operation keys are constrained by database uniqueness. Failed refunds continue to reserve entitlement until an operator verifies their outcome.

PostgreSQL paths lock orders/users, original return lines, payments, and SKU balances with SELECT FOR UPDATE. Competing paths lock SKU balances in sorted order. SQLite demo uses BEGIN IMMEDIATE to serialize transactions because SELECT FOR UPDATE alone is ineffective there. A full PostgreSQL concurrency deployment test is still required before a real rollout.

## Persistence groups

| Group | Tables |
|---|---|
| Identity | users, sessions, login_attempts, addresses |
| Catalogue | categories, size_charts, products, variants |
| Inventory and intention | inventory, stock_movements, cart_lines, reservations |
| Purchase and delivery | orders, order_lines, payments, shipments, tracking_events |
| After-sales | return_requests, return_lines, inspections, exchanges, refunds, refund_allocations |
| Reliable work | inbox_events, outbox_commands, notifications |
| Governance | reviews, audit_events, policy_documents |
| AI | search_indexes, ai_feedback |

31 tables in the initial schema. Money is integer VND. Snapshot JSON belongs to immutable order evidence; changes to profile/catalogue do not rewrite it. Product/size/colour uniqueness is separate from SKU uniqueness. Foreign keys protect retained history, and database checks enforce nonnegative inventory and valid inspection inequalities.

AI indexes approved catalogue descriptions only. Search eligibility intersects all selected predicates on the same active, available SKU. User images/audio are processed in memory and not written into the public index. Advice accesses only approved policy/product evidence; there is no model tool for money, orders or permissions.
