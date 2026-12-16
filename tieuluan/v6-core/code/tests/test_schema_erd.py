"""SQLite Physical 3NF Schema Verification matching Core | 03 - Data Model (ERD) (42 Tables)."""
from __future__ import annotations

import sqlite3
from pathlib import Path

SCHEMA_SQL = Path(__file__).resolve().parents[1] / "database" / "schema.sql"


def test_schema_loads_all_42_tables_with_foreign_keys_enabled() -> None:
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.executescript(SCHEMA_SQL.read_text(encoding="utf-8"))
    tables = {
        r[0]
        for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    }
    assert len(tables) == 42, f"Expected 42 Core ERD tables, found {len(tables)}"
    expected_core = {
        "Account", "Customer", "StaffMember", "Administrator", "SessionToken", "Address",
        "Category", "Collection", "CollectionProduct", "SizeChart", "SizeMeasurement",
        "Product", "ApparelGarment", "FootwearItem", "FashionAccessory", "ProductVariant",
        "Warehouse", "InventoryBalance", "StockReservation", "Cart", "CartLine",
        "Voucher", "VoucherRedemption", "Orders", "OrderLine", "AddressSnapshot",
        "Payment", "CardPayment", "EWalletPayment", "CashOnDelivery",
        "Shipment", "TrackingEvent", "ReturnRequest", "ReturnLine", "Inspection",
        "ReturnRemedy", "RefundRemedy", "ExchangeRemedy",
        "Review", "PolicyDocument", "SearchIndex", "OutboxCommand",
    }
    assert expected_core == tables
    conn.close()


def test_inventory_check_constraint_rejects_oversell_at_db_level() -> None:
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.executescript(SCHEMA_SQL.read_text(encoding="utf-8"))
    conn.execute("INSERT INTO Category (CategoryID, Slug, Name, DisplayOrder) VALUES (1, 'coats', 'Coats', 1)")
    conn.execute("INSERT INTO Product (ProductID, CategoryID, Slug, Title, Material, Published, Revision) VALUES (1, 1, 'coat', 'Coat', 'Wool', 1, 1)")
    conn.execute("INSERT INTO ProductVariant (SKU, ProductID, Size, Colour, UnitPrice, Active) VALUES ('SKU-1', 1, 'M', 'Black', 1000000, 1)")
    conn.execute("INSERT INTO Warehouse (WarehouseID, Code, Name, City, WarehouseType, IsPickupPoint) VALUES (1, 'WH1', 'Main', 'Hanoi', 'Fulfilment', 0)")
    try:
        conn.execute("INSERT INTO InventoryBalance (WarehouseID, SKU, OnHand, Reserved, Damaged, ReorderPoint) VALUES (1, 'SKU-1', 2, 5, 0, 1)")
        assert False, "CHECK constraint Reserved <= OnHand should have fired"
    except sqlite3.IntegrityError:
        pass
    conn.close()
