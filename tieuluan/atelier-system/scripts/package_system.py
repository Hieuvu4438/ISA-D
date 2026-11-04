"""Create the separate portable full-system source ZIP, never bundle runtime secrets."""
from pathlib import Path
import hashlib
import json
import zipfile

root = Path(__file__).resolve().parents[1]
out = root.parent / 'deliverables'
out.mkdir(exist_ok=True)
target = out / 'Atelier_Fashion_System_V4_HieuVD_036.zip'
skip = {'node_modules', 'dist', '__pycache__', '.pytest_cache', '.venv', 'test-results', 'playwright-report', '.git', '.delivery'}
paths = []
for path in root.rglob('*'):
    if not path.is_file() or set(path.relative_to(root).parts) & skip:
        continue
    if path.name == '.env' or (path.name.startswith('.env.') and path.name != '.env.example') or path.name.startswith('.local-processes') or path.suffix in {'.db', '.sqlite', '.sqlite3', '.pyc', '.tsbuildinfo'} or '.db-' in path.name:
        continue
    paths.append(path)
with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as archive:
    for path in sorted(paths):
        archive.write(path, 'atelier-system/'+path.relative_to(root).as_posix())
with zipfile.ZipFile(target) as archive:
    assert archive.testzip() is None
    for path in paths:
        assert archive.read('atelier-system/'+path.relative_to(root).as_posix()) == path.read_bytes()
    names = set(archive.namelist())
    required = ['frontend/package-lock.json', 'frontend/src/main.tsx', 'frontend/src/customer.tsx', 'frontend/src/staff.tsx',
                'backend/app/main.py', 'backend/app/services.py', 'backend/app/models.py', 'backend/app/worker.py',
                'backend/migrations/versions/0001_initial.py', 'database/schema.postgresql.sql', 'docker-compose.yml',
                '.env.example', 'README.md', 'docs/openapi.json', 'evidence/backend-tests.xml',
                'evidence/browser-tests.json', 'evidence/benchmark.json', 'docs/TRACEABILITY.md',
                'evidence/v4/commands.json', 'evidence/v4/backend-tests.xml', 'evidence/v4/browser-tests.json',
                'evidence/v4/schema.json', 'docs/design-mapping.json', 'scripts/verify_v4.py']
    assert all('atelier-system/'+p in names for p in required)
manifest = {'file': target.name, 'files': len(paths), 'bytes': target.stat().st_size,
            'sha256': hashlib.sha256(target.read_bytes()).hexdigest(), 'excluded': sorted(skip | {'.env', '*.db', '*.pyc', '*.tsbuildinfo'})}
(out / 'Atelier_Fashion_System_V4_SHA256.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
print(json.dumps(manifest, indent=2))
