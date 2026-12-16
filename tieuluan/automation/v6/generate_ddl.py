"""
Generate exact 3NF SQLite/ANSI SQL DDL (schema.sql) 1-to-1 from the Orange ERD definitions
for BOTH v6 (67 tables) and v6-core (42 tables), and validate execution in SQLite with
PRAGMA foreign_keys = ON.
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path
from typing import Dict, List, Set, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_03_erd as b3
import build_core_edition as bc

SQL_TYPE_MAP = {
    "bigint": "INTEGER",
    "integer": "INTEGER",
    "varchar": "VARCHAR",
    "decimal": "NUMERIC",
    "timestamp": "TEXT",
    "bit": "INTEGER",
    "text": "TEXT",
}

EXTRA_CHECKS = {
    "ProductVariant": ["CHECK (UnitPrice >= 0)"],
    "InventoryBalance": ["CHECK (OnHand >= 0 AND Reserved >= 0 AND Reserved <= OnHand AND Damaged >= 0)"],
    "CartLine": ["CHECK (Quantity > 0)"],
    "Orders": ["CHECK (ShippingFee >= 0 AND DiscountTotal >= 0 AND GrandTotal >= 0)"],
    "OrderLine": ["CHECK (Quantity > 0 AND UnitPrice >= 0 AND LineDiscount >= 0 AND LineDiscount <= Quantity * UnitPrice)"],
    "StockReservation": ["CHECK (Quantity > 0)"],
    "ReturnLine": ["CHECK (Quantity > 0 AND SaleableQty >= 0 AND SaleableQty <= AcceptedQty AND AcceptedQty <= ReceivedQty AND ReceivedQty <= Quantity)"],
    "RefundRemedy": ["CHECK (Amount > 0)"],
    "Review": ["CHECK (Rating >= 1 AND Rating <= 5)"],
}


def generate_schema_sql(nodes: Set[str], title: str, omit_shipment_carrier: bool = False) -> str:
    # Build FK list per child table
    fks_by_child: Dict[str, List[Tuple[str, str, str, bool]]] = {}
    for p, children, pcol, ccol, _ in b3.SUBTYPE_TREES:
        if p in nodes:
            for ch in children:
                if ch in nodes:
                    fks_by_child.setdefault(ch, []).append((ccol, b3.TABLES[p][0], pcol, True))
    for fk_k, pt, ct, pcol, ccol, ident, fm, tm, name in b3.FOREIGN_KEYS:
        if pt in nodes and ct in nodes:
            fks_by_child.setdefault(ct, []).append((ccol, b3.TABLES[pt][0], pcol, bool(ident)))

    # Topological order: parent tables first so DDL executes cleanly in strict engines
    ordered: List[str] = []
    remaining = [k for k in b3.TABLES if k in nodes]
    placed: Set[str] = set()
    for _ in range(len(remaining) + 2):
        progressed = False
        for k in list(remaining):
            deps = {pt for _, pt, _, _ in fks_by_child.get(k, [])}
            tname_to_key = {b3.TABLES[x][0]: x for x in nodes}
            dep_keys = {tname_to_key[d] for d in deps if d in tname_to_key and tname_to_key[d] != k}
            if dep_keys <= placed:
                ordered.append(k)
                placed.add(k)
                remaining.remove(k)
                progressed = True
        if not progressed:
            ordered.extend(remaining)
            break

    lines = [
        f"-- =============================================================================",
        f"-- Atelier Fashion E-Commerce — {title}",
        f"-- Auto-generated 1-to-1 from the Visual Paradigm Physical 3NF ERD ({len(ordered)} tables)",
        f"-- =============================================================================",
        "PRAGMA foreign_keys = ON;",
        "",
    ]

    for k in ordered:
        tname, cols = b3.TABLES[k]
        if omit_shipment_carrier and k == "Shipment":
            cols = [c for c in cols if c[0] != "CarrierID"]
        pks = [c[0] for c in cols if c[4]]
        col_defs: List[str] = []
        for cn, ct, cl, cs, pk, nul, uq in cols:
            sql_t = SQL_TYPE_MAP.get(ct, "TEXT")
            if ct == "varchar" and cl > 0:
                sql_t = f"VARCHAR({cl})"
            elif ct == "decimal" and cl > 0:
                sql_t = f"DECIMAL({cl}, {cs})"
            parts = [f"    {cn:<20} {sql_t:<16}"]
            if not nul:
                parts.append("NOT NULL")
            if uq:
                parts.append("UNIQUE")
            col_defs.append(" ".join(parts).rstrip())

        if pks:
            col_defs.append(f"    PRIMARY KEY ({', '.join(pks)})")
        for ccol, ref_tbl, ref_col, is_ident in fks_by_child.get(k, []):
            on_del = " ON DELETE CASCADE" if is_ident else ""
            col_defs.append(f"    FOREIGN KEY ({ccol}) REFERENCES {ref_tbl}({ref_col}){on_del}")
        for chk in EXTRA_CHECKS.get(k, []):
            col_defs.append(f"    {chk}")

        lines.append(f"CREATE TABLE {tname} (")
        lines.append(",\n".join(col_defs))
        lines.append(");")
        lines.append("")

    return "\n".join(lines)


def verify_ddl(sql_text: str, expected_tables: int, label: str) -> None:
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.executescript(sql_text)
    actual = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
    conn.close()
    assert len(actual) == expected_tables, f"{label}: expected {expected_tables} tables, got {len(actual)}"
    print(f"[OK] {label}: verified {len(actual)} tables cleanly in SQLite (PRAGMA foreign_keys=ON)!", flush=True)


def main():
    v6_sql_path = Path(r"D:\PROJECTS\ISA-D\tieuluan\v6\code\database\schema.sql")
    core_sql_path = Path(r"D:\PROJECTS\ISA-D\tieuluan\v6-core\code\database\schema.sql")
    v6_sql_path.parent.mkdir(parents=True, exist_ok=True)
    core_sql_path.parent.mkdir(parents=True, exist_ok=True)

    v6_sql = generate_schema_sql(set(b3.TABLES.keys()), "V6 Enterprise Edition (67 Tables)", omit_shipment_carrier=False)
    v6_sql_path.write_text(v6_sql, encoding="utf-8")
    verify_ddl(v6_sql, len(b3.TABLES), "v6/code/database/schema.sql")

    core_sql = generate_schema_sql(set(bc.CORE_ERD_GRID.keys()), "V6 Core Thesis Edition (42 Tables)", omit_shipment_carrier=True)
    core_sql_path.write_text(core_sql, encoding="utf-8")
    verify_ddl(core_sql, len(bc.CORE_ERD_GRID), "v6-core/code/database/schema.sql")


if __name__ == "__main__":
    main()
