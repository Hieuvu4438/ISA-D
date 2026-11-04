"""Check implemented surface/contracts and executed evidence before packaging."""
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'backend'))
from app.main import app
from app.models import Base
from sqlalchemy.schema import CreateTable
from sqlalchemy.dialects import postgresql

for table in Base.metadata.sorted_tables:
    assert str(CreateTable(table).compile(dialect=postgresql.dialect()))
assert len(Base.metadata.tables) == 31
openapi = app.openapi()
stored = json.loads((root / 'docs/openapi.json').read_text(encoding='utf-8'))
assert stored == openapi
assert len(openapi['paths']) == 62
for path in ['/api/products', '/api/cart', '/api/checkout', '/api/orders/{order_id}/returns', '/api/staff/refunds',
             '/api/staff/reports', '/api/ai/search', '/api/ai/voice', '/api/ai/image', '/api/ai/advice', '/api/webhooks/stripe']:
    assert path in openapi['paths'], path
for filename in ['backend/app/adapters.py', 'backend/app/worker.py', 'frontend/src/main.tsx', 'frontend/src/customer.tsx',
                 'frontend/src/staff.tsx', 'frontend/package-lock.json', 'database/schema.postgresql.sql', '.env.example',
                 'docker-compose.yml', 'README.md', 'docs/INTEGRATIONS.md', 'docs/OPERATIONS.md']:
    assert (root / filename).is_file(), filename
trace = (root / 'docs/TRACEABILITY.md').read_text(encoding='utf-8')
for prefix, n in [('FR', 20), ('AI', 5)]:
    for i in range(1, n+1):
        assert f'{prefix}{i:02}' in trace
tree = ET.parse(root / 'evidence/backend-tests.xml').getroot()
suites = [tree] if tree.tag == 'testsuite' else tree.findall('testsuite')
assert sum(int(x.attrib['tests']) for x in suites) == 25
assert sum(int(x.attrib.get('failures', 0))+int(x.attrib.get('errors', 0)) for x in suites) == 0
browser = json.loads((root / 'evidence/browser-tests.json').read_text(encoding='utf-8'))
assert browser['stats']['expected'] == 4 and browser['stats']['unexpected'] == browser['stats']['flaky'] == 0
benchmark = json.loads((root / 'evidence/benchmark.json').read_text(encoding='utf-8'))
assert len(benchmark['results']) == 4
assert all(v['successes'] == v['n'] for v in benchmark['results'].values())
assert len(list((root / 'evidence/screenshots').glob('*.png'))) == 8
assert (root / 'frontend/dist/index.html').is_file(), 'Production frontend build missing in workspace'
summary = {'tables': 31, 'openapi_paths': len(openapi['paths']), 'backend_passed': 25, 'browser_passed': 4,
           'screenshots': 8, 'benchmark_cases': 4, 'frontend_build': True,
           'postgresql_ddl_compiles': True, 'postgresql_runtime_tested': False, 'real_external_providers_tested': False}
(root / 'evidence/completion-audit.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
print(json.dumps(summary, indent=2))
