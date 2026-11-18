"""Re-run the application evidence used by the V5 evaluation chapter."""

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'evidence/v5'


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    npm = 'npm.cmd' if os.name == 'nt' else 'npm'
    npx = 'npx.cmd' if os.name == 'nt' else 'npx'
    environment = dict(
        os.environ, PYTHONIOENCODING='utf-8', APP_ENV='development', PAYMENT_PROVIDER='mock',
        ATELIER_SCREENSHOTS=str(OUT / 'screenshots'),
        PLAYWRIGHT_JSON_OUTPUT_FILE=str(OUT / 'browser-tests.json'),
        ATELIER_BENCHMARK_OUTPUT=str(OUT / 'benchmark.json'),
        ATELIER_SCHEMA_OUTPUT=str(OUT / 'schema.json'),
    )
    commands = [
        ('backend', ROOT, [sys.executable, '-m', 'pytest', '-q', '-o', 'junit_family=xunit1',
                           'backend/tests', '--junitxml=evidence/v5/backend-tests.xml']),
        ('frontend-build', ROOT / 'frontend', [npm, 'run', 'build']),
        ('browser', ROOT / 'frontend', [npx, 'playwright', 'test', '--config=playwright.v4.config.ts',
                                       '--reporter=list,json']),
        ('benchmark', ROOT, [sys.executable, 'scripts/benchmark.py']),
        ('schema', ROOT, [sys.executable, 'scripts/verify_schema.py']),
    ]
    results = []
    for name, directory, command in commands:
        started = datetime.now(timezone.utc)
        run = subprocess.run(command, cwd=directory, env=environment, capture_output=True,
                             text=True, encoding='utf-8', errors='replace')
        log = OUT / f'{name}.log'
        log.write_text(run.stdout + '\n' + run.stderr, encoding='utf-8', newline='\n')
        results.append({
            'name': name, 'command': command, 'directory': directory.relative_to(ROOT).as_posix(),
            'started_at_utc': started.isoformat(),
            'finished_at_utc': datetime.now(timezone.utc).isoformat(),
            'exit_code': run.returncode, 'log_sha256': hashlib.sha256(log.read_bytes()).hexdigest(),
        })
        (OUT / 'commands.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
        print(f'{name}: {run.returncode}', flush=True)
        if run.returncode:
            print((run.stdout + run.stderr)[-4000:], flush=True)
            raise SystemExit(run.returncode)


if __name__ == '__main__':
    main()
