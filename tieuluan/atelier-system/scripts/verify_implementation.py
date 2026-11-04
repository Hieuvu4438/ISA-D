"""Check design responsibility mapping and fingerprint the application source."""
import ast
import hashlib
import json
import sys
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
IGNORED = {'node_modules', '__pycache__', '.pytest_cache', '.git', '.venv', 'dist', 'test-results', 'playwright-report', '.delivery'}


def source_files():
    for directory in ['backend', 'frontend', 'scripts', 'database', 'docs', '.github']:
        for path in sorted((ROOT / directory).rglob('*')):
            if not path.is_file() or set(path.relative_to(ROOT).parts) & IGNORED:
                continue
            if path.suffix not in {'.py', '.json', '.ts', '.tsx', '.css', '.sql', '.md', '.ini', '.html', '.mako', '.ps1', '.sh', '.yml'}:
                continue
            if path.name.endswith('.tsbuildinfo'):
                continue
            yield path
    for name in ['.env.example', '.gitignore', '.gitattributes', 'README.md', 'docker-compose.yml', 'backend/requirements.txt', 'backend/requirements-ai.txt', 'backend/Dockerfile', 'frontend/Dockerfile', 'frontend/nginx.conf']:
        yield ROOT / name


def main():
    sys.path.insert(0, str(ROOT / 'backend'))
    from app.main import app
    contract = json.loads((ROOT / 'docs/openapi.json').read_text(encoding='utf-8'))
    observed = json.loads((ROOT / 'evidence/v4/openapi.json').read_text(encoding='utf-8'))
    assert contract == app.openapi() == observed
    design = json.loads((ROOT / 'docs/design-baseline-v3.json').read_text())
    mapping = json.loads((ROOT / 'docs/design-mapping.json').read_text())
    assert {x['name'] for x in design['classes']} == {x['design_class'] for x in mapping}
    assert len(mapping) == 18
    for row in mapping:
        tree = ast.parse((ROOT / row['file']).read_text(encoding='utf-8'))
        node = next(n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name == row['symbol'])
        assert row['line'] == node.lineno
    # These are finite dependency rules, not a claim of strict ports architecture.
    for name, prohibited in {'models': {'main', 'services', 'worker', 'ai', 'adapters'},
                             'db': {'main', 'services', 'worker', 'ai', 'adapters', 'security'},
                             'adapters': {'main', 'worker', 'services'},
                             'services': {'main', 'worker', 'adapters'}}.items():
        tree = ast.parse((ROOT / f'backend/app/{name}.py').read_text(encoding='utf-8'))
        imports = {n.module.split('.')[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.level and n.module}
        assert not imports & prohibited, (name, imports & prohibited)
    inventory = {p.relative_to(ROOT).as_posix(): {'sha256': hashlib.sha256(p.read_bytes()).hexdigest(), 'bytes': p.stat().st_size} for p in sorted(set(source_files()))}
    result = {'checked_at_utc': datetime.now(timezone.utc).isoformat(), 'design_classes_mapped': len(mapping),
              'openapi_matches_source_and_http': True, 'openapi_paths': len(contract['paths']),
              'all_mapping_symbols_exist': True, 'finite_dependency_rules_passed': True,
              'limitation': 'Responsibility mapping, not nominal class/signature equality or complete architecture certification.',
              'source_files': inventory}
    out = ROOT / 'evidence/v4/implementation.json'; out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2), encoding='utf-8')
    print({'mapped': len(mapping), 'source_files': len(inventory)})


if __name__ == '__main__':
    main()
