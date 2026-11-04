"""Run real build/test commands and record their outcomes, without fabricating evidence."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import os
import platform
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'evidence/v4'


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    records = []
    env = dict(os.environ, PYTHONIOENCODING='utf-8', ATELIER_SCREENSHOTS='../evidence/v4/screenshots', ATELIER_BENCHMARK_OUTPUT='evidence/v4/benchmark.json')
    npm = 'npm.cmd' if os.name == 'nt' else 'npm'
    npx = 'npx.cmd' if os.name == 'nt' else 'npx'
    commands = [
        ('backend', ROOT / 'backend', [sys.executable, '-m', 'pytest', '-q', '--junitxml=../evidence/v4/backend-tests.xml']),
        ('frontend-build', ROOT / 'frontend', [npm, 'run', 'build']),
        ('browser', ROOT / 'frontend', [npx, 'playwright', 'test', '--config=playwright.v4.config.ts']),
        ('benchmark', ROOT, [sys.executable, 'scripts/benchmark.py']),
        ('schema', ROOT, [sys.executable, 'scripts/verify_schema.py']),
        ('dependency-audit', ROOT / 'frontend', [npm, 'audit', '--json']),
    ]
    for name, cwd, command in commands:
        start = datetime.now(timezone.utc).isoformat()
        process = subprocess.run(command, cwd=cwd, env=env, capture_output=True, text=True, encoding='utf-8', errors='replace')
        log = process.stdout + '\n' + process.stderr
        log_path = OUT / (name + '.log')
        log_path.write_text(log, encoding='utf-8', newline='\n')
        record = {'name': name, 'cwd': cwd.relative_to(ROOT).as_posix(), 'command': command,
                  'started_at_utc': start, 'finished_at_utc': datetime.now(timezone.utc).isoformat(),
                  'exit_code': process.returncode, 'log_sha256': hashlib.sha256(log_path.read_bytes()).hexdigest()}
        records.append(record)
        (OUT / 'commands.json').write_text(json.dumps({'platform': platform.platform(), 'python': platform.python_version(), 'commands': records}, indent=2), encoding='utf-8')
        print(name, process.returncode, flush=True)
        if process.returncode:
            print(log[-7000:], flush=True)
            raise SystemExit(process.returncode)


if __name__ == '__main__':
    main()
