"""Inspect the browser run's actual saved SQLite DB and capture a read-only viewer."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import html
import json
import sqlite3
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'atelier-system/evidence/v4'
database = max((ROOT / 'atelier-system/evidence').glob('runtime-v4-*.db'), key=lambda p: p.stat().st_mtime)
connection = sqlite3.connect(database.as_uri() + '?mode=ro', uri=True)
connection.row_factory = sqlite3.Row
queries = {
    'Saved order, original SKU and verified mock payment':
        'SELECT substr(o.id,1,8) AS order_ref, o.status, l.sku, l.quantity, o.total, p.status AS payment_status '
        'FROM orders o JOIN order_lines l ON l.order_id=o.id JOIN payments p ON p.order_id=o.id',
    'Stock after dispatch':
        "SELECT sku,on_hand,reserved,on_hand-reserved AS available FROM inventory WHERE sku='AT-01-M-1'",
    'Schema version': 'SELECT version_num FROM alembic_version',
}
# Browser startup creates the schema via ORM; it deliberately does not claim an
# Alembic revision. A separate migrated DB was verified by verify_schema.py.
queries.pop('Schema version')
results = {name: {'sql': sql, 'rows': [dict(r) for r in connection.execute(sql)]} for name, sql in queries.items()}
tables = [r[0] for r in connection.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
integrity = connection.execute('PRAGMA integrity_check').fetchone()[0]
foreign_keys = list(connection.execute('PRAGMA foreign_key_check'))
assert len(tables) == 31 and integrity == 'ok' and not foreign_keys
assert results[next(iter(results))]['rows'][0]['status'] == 'Delivered'
ddl = connection.execute("SELECT sql FROM sqlite_master WHERE name='order_lines'").fetchone()[0]
connection.close()
record = {'captured_at_utc': datetime.now(timezone.utc).isoformat(), 'source_database': database.name,
          'source_sha256': hashlib.sha256(database.read_bytes()).hexdigest(), 'tables': tables,
          'integrity': integrity, 'foreign_key_violations': len(foreign_keys), 'queries': results,
          'order_lines_ddl': ddl, 'synthetic_data': True}
(OUT / 'database-snapshot.json').write_text(json.dumps(record, indent=2), encoding='utf-8')
parts = ['<h1>Atelier — SQLite evidence viewer (read only)</h1>',
         f'<p>Browser execution database: {html.escape(database.name)}<br>Captured: {record["captured_at_utc"]}</p>',
         '<p><b>Synthetic demonstration data · Mock payment/carrier · 31 tables · integrity_check = ok · FK violations = 0</b></p>']
for name, result in results.items():
    parts += ['<h2>'+html.escape(name)+'</h2>', '<pre>'+html.escape(result['sql'])+'</pre>']
    rows = result['rows']
    if rows:
        parts += ['<table><tr>'+''.join('<th>'+html.escape(k)+'</th>' for k in rows[0])+'</tr>']
        parts += ['<tr>'+''.join('<td>'+html.escape(str(v))+'</td>' for v in row.values())+'</tr>' for row in rows]
        parts += ['</table>']
parts += ['<h2>Actual CREATE TABLE: order_lines</h2><pre>'+html.escape(ddl)+'</pre>']
page_html = '<!doctype html><meta charset="utf-8"><title>Read-only database evidence</title><style>body{font:17px Arial;margin:32px;color:#222;background:#fff}h1{font-size:27px}h2{font-size:20px;margin-top:24px}p{line-height:1.6}pre{white-space:pre-wrap;font:15px Consolas;background:#f3f3f3;padding:12px;line-height:1.35}table{border-collapse:collapse;width:100%}td,th{border:1px solid #aaa;padding:10px;text-align:left}th{background:#eee}</style>'+''.join(parts)
viewer = OUT / 'database-viewer.html'; viewer.write_text(page_html, encoding='utf-8')
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel='chrome', headless=True)
    page = browser.new_page(viewport={'width': 1440, 'height': 1100}, device_scale_factor=1)
    page.goto(viewer.as_uri()); page.screenshot(path=str(OUT / 'screenshots/database-viewer.png'), full_page=True)
    browser.close()
print({'tables': len(tables), 'integrity': integrity, 'snapshot': 'evidence/v4/database-snapshot.json'})
