# Executed evidence and scope

- `backend-tests.xml`: 25 passing isolated backend/API tests, including concurrency and negative cases.
- `browser-tests.json`: 4 passing headless Chrome scenarios against React + FastAPI.
- `screenshots/`: eight actual browser captures, desktop and mobile, with persisted synthetic records.
- `benchmark.json`: measured ASGI/TestClient API timings, one client, file SQLite, 8 products/43 variants; protocol and host details are inside the file.
- `completion-audit.json`: source-contract and evidence checks emitted by the packaging audit.

The demonstration uses mock payment/carrier providers. Successful event handling does not imply actual money transfer, delivery, or a tested third-party integration. Browser screenshot report totals are a snapshot of repeated local demo runs. They are not sales evidence or benchmark inputs.

Migration 0001 was applied successfully on a separate SQLite database. PostgreSQL SQL compiled, but PostgreSQL/Compose runtime was not tested: the Docker Desktop Linux engine was not running. The daemon's missing named pipe was observed; no installation or privileged startup was performed.

Real providers, neural encoders, generated advice, full-load NFR targets, restore RPO/RTO and month-long availability have no measured results here. Configuration/adapter code or proposed verification is supplied. No mock values are presented as measured external-service accuracy or throughput.
