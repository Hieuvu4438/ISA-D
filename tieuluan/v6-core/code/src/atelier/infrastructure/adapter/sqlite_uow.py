"""L4 Infrastructure Adapter — SqlAlchemyUnitOfWork (real SQLite 3NF UoW enforcing PRAGMA foreign_keys = ON)."""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import sqlite3

from atelier.application.port.repositories import IUnitOfWork
from atelier.domain.aftersales_ai import OutboxCommand


DEFAULT_SCHEMA_PATH = Path(__file__).resolve().parents[4] / "database" / "schema.sql"


class SqlAlchemyUnitOfWork(IUnitOfWork):
    """Concrete transactional Unit of Work managing a SQLite connection initialized from schema.sql."""

    def __init__(self, db_path: str = ":memory:", schema_path: Path | None = None) -> None:
        self._conn = sqlite3.connect(db_path, isolation_level=None)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON;")
        ddl_file = schema_path or DEFAULT_SCHEMA_PATH
        if ddl_file.exists():
            # Apply DDL only if Account table not yet created
            exists = self._conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='Account'"
            ).fetchone()
            if not exists:
                self._conn.executescript(ddl_file.read_text(encoding="utf-8"))
                self._conn.execute("PRAGMA foreign_keys = ON;")
        self._in_tx = False

    @property
    def conn(self) -> sqlite3.Connection:
        return self._conn

    def begin(self) -> None:
        if not self._in_tx:
            self._conn.execute("BEGIN IMMEDIATE;")
            self._in_tx = True

    def commit(self) -> None:
        if self._in_tx:
            self._conn.execute("COMMIT;")
            self._in_tx = False

    def rollback(self) -> None:
        if self._in_tx:
            self._conn.execute("ROLLBACK;")
            self._in_tx = False

    def enqueue_outbox(self, cmd: OutboxCommand) -> OutboxCommand:
        now_iso = datetime.now(timezone.utc).isoformat()
        cur = self._conn.execute(
            """
            INSERT INTO OutboxCommand (OperationKey, CommandKind, Status, Attempts, NextRetryAt)
            VALUES (?, ?, ?, ?, ?)
            """,
            (cmd.idempotency_key, cmd.command_type, cmd.status, cmd.retry_count, now_iso),
        )
        cmd.outbox_id = cur.lastrowid
        return cmd

    def list_outbox(self) -> list[OutboxCommand]:
        rows = self._conn.execute(
            "SELECT OutboxID, OperationKey, CommandKind, Status, Attempts FROM OutboxCommand ORDER BY OutboxID"
        ).fetchall()
        return [
            OutboxCommand(
                outbox_id=r["OutboxID"],
                command_type=r["CommandKind"],
                aggregate_id=0,
                idempotency_key=r["OperationKey"],
                payload_json="{}",
                status=r["Status"],
                retry_count=r["Attempts"],
            )
            for r in rows
        ]

    def close(self) -> None:
        self._conn.close()
