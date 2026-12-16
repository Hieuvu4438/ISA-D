"""SQLite Physical 3NF Schema Verification matching V6 | 03 - Data Model (ERD) (67 Tables)."""
from __future__ import annotations

import sqlite3
from pathlib import Path

SCHEMA_SQL = Path(__file__).resolve().parents[1] / "database" / "schema.sql"


def test_schema_loads_all_67_enterprise_tables_with_foreign_keys_enabled() -> None:
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.executescript(SCHEMA_SQL.read_text(encoding="utf-8"))
    tables = {
        r[0]
        for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    }
    assert len(tables) == 67, f"Expected 67 Enterprise V6 ERD tables, found {len(tables)}"
    for required in (
        "Account", "BodyProfile", "LoyaltyAccount", "LoyaltyTransaction", "Wishlist", "WishlistItem",
        "Lookbook", "LookbookItem", "ProductMedia", "Supplier", "PurchaseOrder", "PurchaseOrderLine",
        "StockMovement", "BankTransferPayment", "Carrier", "StoreCreditRemedy", "RefundAllocation",
        "AdviceSession", "PolicyCitation", "AIFeedback", "ProductEmbedding", "EvaluationRun",
        "InboxEvent", "OutboxCommand", "AuditEvent", "Notification", "SupportTicket",
    ):
        assert required in tables, f"Missing enterprise table: {required}"
    conn.close()
