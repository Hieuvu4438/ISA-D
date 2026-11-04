"""Publish a clean application-only snapshot to the user-authorized GitHub repo."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'atelier-system'
CHECKOUT = SOURCE / '.delivery/source'
SKIP = {'node_modules', 'dist', '__pycache__', '.pytest_cache', '.venv', 'test-results', 'playwright-report', '.git', '.delivery'}


def run(*args):
    result = subprocess.run(['git', *args], cwd=CHECKOUT, text=True, encoding='utf-8', errors='replace', capture_output=True)
    assert result.returncode == 0, result.stderr
    return result.stdout.strip()


def main():
    files = []
    for path in SOURCE.rglob('*'):
        if not path.is_file() or set(path.relative_to(SOURCE).parts) & SKIP:
            continue
        if path.name == '.env' or (path.name.startswith('.env.') and path.name != '.env.example') or path.name.startswith('.local-processes'):
            continue
        if path.suffix in {'.db', '.sqlite', '.sqlite3', '.pyc', '.tsbuildinfo'} or '.db-' in path.name:
            continue
        if path.stat().st_size > 20_000_000:
            raise AssertionError(f'Unexpected large source file: {path.name}')
        if path.suffix in {'.py', '.ts', '.tsx', '.json', '.md', '.yml', '.txt'}:
            data = path.read_text(encoding='utf-8')
            assert not re.search(r'ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}|sk_live_[A-Za-z0-9]{20,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----', data), path.name
        files.append(path)
    CHECKOUT.mkdir(parents=True, exist_ok=True)
    for path in files:
        target = CHECKOUT / path.relative_to(SOURCE)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
    if not (CHECKOUT / '.git').exists():
        run('init', '-b', 'main')
        run('remote', 'add', 'origin', 'https://github.com/Hieuvu4438/atelier-fashion-v4.git')
    run('add', '--all')
    run('add', '--renormalize', '.')
    if run('status', '--porcelain'):
        run('commit', '-m', 'feat: publish Atelier Fashion V4 implementation and verified execution evidence')
    commit = run('rev-parse', 'HEAD')
    print(run('push', '-u', 'origin', 'main'), flush=True)
    remote = run('ls-remote', 'origin', 'refs/heads/main').split()[0]
    assert remote == commit
    tracked = run('ls-files').splitlines()
    assert len(tracked) == len(files), (len(tracked), len(files))
    for path in files:
        relative = path.relative_to(SOURCE).as_posix()
        assert relative in tracked, relative
        assert (CHECKOUT / relative).read_bytes() == path.read_bytes()
        assert subprocess.check_output(['git','show',f'HEAD:{relative}'],cwd=CHECKOUT)==path.read_bytes(), ('Published blob differs',relative)
    result = {'repository': 'https://github.com/Hieuvu4438/atelier-fashion-v4', 'branch':'main',
              'commit':commit,'remote_commit_verified':True,'source_files':len(files),
              'published_at_utc':datetime.now(timezone.utc).isoformat(),
              'files': {p.relative_to(SOURCE).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}}
    (ROOT / 'research/v4-source-delivery.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print({k:v for k,v in result.items() if k!='files'})


if __name__ == '__main__':
    main()
