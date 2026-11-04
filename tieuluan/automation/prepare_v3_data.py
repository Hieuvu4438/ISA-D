"""Derive the V3 data dictionary and executable DDL from the V2 ORM.

Does not modify the V2 application database. Run from the repository root.
"""
from pathlib import Path
import json
import sqlite3
import sys
from sqlalchemy import create_engine
from sqlalchemy.schema import CreateTable, CreateIndex
from sqlalchemy.dialects import postgresql, sqlite

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'atelier-system/backend'))
from app.db import Base
from app import models

out = ROOT / 'database-v3'
out.mkdir(exist_ok=True)
tables = list(Base.metadata.sorted_tables)
dictionary = []
for dialect, filename in [(sqlite.dialect(), 'schema.sqlite.sql'),
                          (postgresql.dialect(), 'schema.postgresql.sql')]:
    statements = ['-- Generated from atelier-system/backend/app/models.py; no data.']
    if filename.startswith('schema.sqlite'):
        statements.append('PRAGMA foreign_keys=ON;')
    for table in tables:
        statements.append(str(CreateTable(table).compile(dialect=dialect)).strip() + ';')
        for index in sorted(table.indexes, key=lambda i: i.name):
            statements.append(str(CreateIndex(index).compile(dialect=dialect)) + ';')
    (out / filename).write_text('\n\n'.join(statements) + '\n', encoding='utf-8')
for table in tables:
    dictionary.append({'table': table.name, 'columns': [
        {'name': c.name, 'type': str(c.type), 'nullable': c.nullable,
         'primary_key': c.primary_key,
         'references': sorted(str(f.target_fullname) for f in c.foreign_keys)}
        for c in table.columns],
        'constraints': sorted(str(c) for c in table.constraints
                              if c.__class__.__name__ == 'CheckConstraint')})
(out / 'dictionary.json').write_text(json.dumps(dictionary, indent=2), encoding='utf-8')
# Rebuild a separate report evidence database from generated SQL.
db_path = out / 'atelier_v3_schema.db'
if db_path.exists():
    db_path.unlink()
with sqlite3.connect(db_path) as connection:
    connection.executescript((out / 'schema.sqlite.sql').read_text(encoding='utf-8'))
    names = [r[0] for r in connection.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
    foreign_keys = {n: connection.execute(f'PRAGMA foreign_key_list("{n}")').fetchall()
                    for n in names}
    result = {'database': str(db_path.relative_to(ROOT)), 'tables': names,
              'table_count': len(names),
              'foreign_key_count': sum(map(len, foreign_keys.values())),
              'integrity_check': connection.execute('PRAGMA integrity_check').fetchone()[0],
              'foreign_key_check': connection.execute('PRAGMA foreign_key_check').fetchall(),
              'postgresql_executed': False}
assert names == sorted(t.name for t in tables)
assert result['integrity_check'] == 'ok' and not result['foreign_key_check']
(out / 'verification.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
def tex(value):
    return str(value).replace('_', r'\_').replace('&', r'\&')
lines = [r'\begin{longtable}{P{.22\linewidth}P{.67\linewidth}}',
         r'\caption{Implemented tables, primary keys and foreign-key relationships}\\',
         r'\toprule Table & Keys and references \\\midrule\endfirsthead',
         r'\toprule Table & Keys and references \\\midrule\endhead']
for table in tables:
    pk = ', '.join(c.name for c in table.primary_key.columns)
    refs = '; '.join(f'{c.name} -> {f.target_fullname}' for c in table.columns for f in c.foreign_keys)
    lines.append(tex(table.name) + ' & ' + tex('PK: ' + pk + ('. FK: ' + refs if refs else '. No foreign keys.')) + r'\\')
lines.extend([r'\bottomrule', r'\end{longtable}'])
(ROOT / 'report-v3/data-relations.tex').write_text('\n'.join(lines), encoding='utf-8')
print(json.dumps(result, indent=2))
