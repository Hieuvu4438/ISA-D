# Operations and honest deployment boundaries

1. Apply migrations to an empty/staging DB, create an initial admin with the CLI and enrol TOTP. Provision operational staff through role management. Public registration always creates customer only.
2. Production startup rejects mock payments, shared demo seeding and insecure session cookies. Terminate HTTPS at a trusted reverse proxy, set FRONTEND_URL to the actual origin and COOKIE_SECURE=true. Do not expose PostgreSQL publicly. The supplied Compose is a local demonstration topology.
3. Supply provider credentials through environment/secret storage. Register Stripe and carrier callback URLs, verify signed test events and compare local/provider references before real capture. The generic carrier adapter needs the selected carrier's field mapping.
4. Run a worker continuously. Inbox/outbox work has persisted retries, attempts, leases, due times and exception states. Finance can request provider reconciliation or retry the same work item. Never clear a refund commitment merely because a network call timed out.
5. After a catalogue change, an outbox index command is recorded; the next search detects the new corpus hash and rebuilds local vectors. Optional model versions must be evaluated separately before enabling. The baseline model cache is process-local, so each API process builds its own representation.
6. Stock reconciliation compares Inventory.reserved with active Reservations. Review every discrepancy before reopening sales. Receive carrier-returned goods through physical inspection, not by confirming a refund.
7. Back up PostgreSQL plus its WAL with an approved schedule and restricted off-host storage. `scripts/backup-postgres.sh` provides a dump starting point. Restore into a separate database, reconcile outstanding provider operations before resuming workers, and measure the 15-minute RPO / 4-hour RTO rather than assuming them.
8. Retention, erasure, audit access, encryption at rest, log redaction, cancellation/exchange rules and financial compliance need a retailer-approved policy. The fictional 14-day window is a case assumption.

## Current verification boundary

Executed: SQLite API integration/concurrency tests, browser customer/warehouse/finance workflows in Chrome, frontend production build, SQLite Alembic migration, local API microbenchmark. Evidence files record results. The schema also compiles to PostgreSQL SQL.

Not claimed executed: Docker deployment, PostgreSQL runtime/load tests, real Stripe/carrier/SMTP, neural model downloads/inference, LLM generation, real merchant migration, backup restore drills, month-long availability, security audit and WCAG certification. These have implementation/configuration or proposed acceptance methods; none is reported as a measured success.

## Development defaults

SQLite serializes all transactions, including read sessions, to keep the demo's concurrency semantics clear. Use PostgreSQL and tune query/index behavior for deployed traffic. API lists are capped or intended for the small demonstration dataset; large-store pagination/search indexing and distributed rate limiting remain deployment work. Login throttling is database-backed by email/IP; a front proxy should also bound anonymous uploads/search traffic.

Known product-policy edge: if an inspected exchange is withdrawn, the application keeps its allocated return entitlement pending Customer Service resolution instead of freeing units that could be refunded twice. The customer can choose a refund directly. This intentional conservative exception is visible in the request decision text.
