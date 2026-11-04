"""Regenerate initial migration/schema only before the first published database release."""
import sys
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.schema import CreateTable, CreateIndex
from sqlalchemy.dialects import postgresql
from alembic.migration import MigrationContext
from alembic.autogenerate import produce_migrations, render_python_code

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'backend'))
from app.db import Base
from app import models

with create_engine('sqlite:///:memory:').connect() as connection:
    migration = produce_migrations(MigrationContext.configure(connection), Base.metadata)
    upgrade = render_python_code(migration.upgrade_ops)
    downgrade = render_python_code(migration.downgrade_ops)
source = '"""Initial Atelier Fashion schema; frozen migration, independent of future model changes."""\nfrom alembic import op\nimport sqlalchemy as sa\n\nrevision="0001"\ndown_revision=None\nbranch_labels=None\ndepends_on=None\n\ndef upgrade():\n'+upgrade+'\n\ndef downgrade():\n'+downgrade+'\n'
(root / 'backend/migrations/versions/0001_initial.py').write_text(source, encoding='utf-8')
target = root / 'database'
target.mkdir(exist_ok=True)
dialect = postgresql.dialect()
statements = [str(CreateTable(t).compile(dialect=dialect))+';' for t in Base.metadata.sorted_tables]
statements += [str(CreateIndex(index).compile(dialect=dialect))+';' for table in Base.metadata.sorted_tables for index in table.indexes]
(target / 'schema.postgresql.sql').write_text('-- PostgreSQL baseline. Normally apply through Alembic, not both.\n\n'+'\n\n'.join(statements), encoding='utf-8')
print('Frozen initial migration and PostgreSQL SQL:', len(Base.metadata.tables), 'tables')
