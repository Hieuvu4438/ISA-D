"""Execute the frozen migration and compare its schema with the live ORM metadata."""
from pathlib import Path
from datetime import datetime, timezone
import json
import os
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'backend'))
from sqlalchemy import inspect
from app.db import Base, make_engine
from app import models


def signature(engine):
    view = inspect(engine)
    result = {}
    for name in sorted(set(view.get_table_names()) - {'alembic_version'}):
        result[name] = {
            'columns': [(c['name'], str(c['type']), c['nullable']) for c in view.get_columns(name)],
            'primary_key': view.get_pk_constraint(name)['constrained_columns'],
            'foreign_keys': sorted((f['constrained_columns'], f['referred_table'], f['referred_columns']) for f in view.get_foreign_keys(name)),
            'unique': sorted(tuple(c['column_names']) for c in view.get_unique_constraints(name)),
            'checks': sorted(c['sqltext'] for c in view.get_check_constraints(name)),
        }
    return result


def main():
    with tempfile.TemporaryDirectory(prefix='atelier-v4-schema-') as folder:
        target = Path(folder) / 'migrated.db'
        env = dict(os.environ, DATABASE_URL=f'sqlite:///{target.as_posix()}', DEMO_SEED='false', PYTHONIOENCODING='utf-8')
        result = subprocess.run([sys.executable, '-m', 'alembic', 'upgrade', 'head'], cwd=ROOT / 'backend', env=env, text=True, capture_output=True)
        assert result.returncode == 0, result.stderr
        migrated = make_engine(env['DATABASE_URL'])
        reference = make_engine(f'sqlite:///{Path(folder).as_posix()}/orm.db')
        Base.metadata.create_all(reference)
        actual, expected = signature(migrated), signature(reference)
        assert actual == expected, 'Frozen migration differs from ORM schema'
        with migrated.connect() as connection:
            revision = connection.exec_driver_sql('select version_num from alembic_version').scalar_one()
            integrity = connection.exec_driver_sql('PRAGMA integrity_check').scalar_one()
            violations = connection.exec_driver_sql('PRAGMA foreign_key_check').all()
        assert revision == '0001' and integrity == 'ok' and not violations
        output = {'checked_at_utc': datetime.now(timezone.utc).isoformat(), 'dialect': 'SQLite',
                  'migration_revision': revision, 'orm_migration_exact_match': True,
                  'tables': len(actual), 'foreign_keys': sum(len(x['foreign_keys']) for x in actual.values()),
                  'integrity_check': integrity, 'foreign_key_violations': len(violations), 'schema': actual,
                  'limitation': 'PostgreSQL DDL supplied separately; PostgreSQL runtime not tested here.'}
        dest = Path(os.environ.get('ATELIER_SCHEMA_OUTPUT', ROOT / 'evidence/v4/schema.json'))
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(output, indent=2), encoding='utf-8')
        migrated.dispose(); reference.dispose()
        print({k: v for k, v in output.items() if k != 'schema'})


if __name__ == '__main__':
    main()
