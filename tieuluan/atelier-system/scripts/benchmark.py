"""Measured in-process HTTP API timings with a fresh synthetic SQLite database.

This is NOT a 100-user load test or a production latency/availability claim.
"""
import json
import os
import platform
import statistics
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'backend'))
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select
from app.db import Base, make_engine, get_db
from app.main import app
from app.models import *
from app.seed import seed, DEMO_PASSWORD
import sqlalchemy
import fastapi
import sklearn


def percent(values, percentile):
    ordered = sorted(values)
    position = (len(ordered)-1)*percentile/100
    low = int(position)
    high = min(len(ordered)-1, low+1)
    return ordered[low]+(ordered[high]-ordered[low])*(position-low)


def main():
    with tempfile.TemporaryDirectory(prefix='atelier-benchmark-') as tmp:
        engine = make_engine(f'sqlite:///{Path(tmp) / "benchmark.db"}')
        Base.metadata.create_all(engine)
        factory = sessionmaker(engine, expire_on_commit=False)
        with factory.begin() as db:
            seed(db)
            for stock in db.scalars(select(Inventory)):
                stock.on_hand = 1000

        def dependency():
            with factory() as db:
                try:
                    yield db
                    db.commit()
                except Exception:
                    db.rollback()
                    raise
        app.dependency_overrides[get_db] = dependency
        c = TestClient(app)
        login = c.post('/api/auth/login', json={'email': 'customer@atelier.local', 'password': DEMO_PASSWORD}).json()
        c.headers['X-CSRF-Token'] = login['csrf']
        summary = {'measured_at_utc': datetime_utc(), 'environment': {'python': platform.python_version(), 'platform': platform.platform(),
                   'processor': platform.processor(), 'logical_cpu_count': os.cpu_count(), 'fastapi': fastapi.__version__,
                   'sqlalchemy': sqlalchemy.__version__, 'sklearn': sklearn.__version__},
                   'protocol': {'transport': 'FastAPI TestClient/ASGI in-process', 'database': 'SQLite file, BEGIN IMMEDIATE',
                                'catalogue_products': 8, 'variants': 43, 'concurrent_clients': 1, 'warmup_requests': 5,
                                'timing': 'perf_counter wall clock; excludes client setup and seed; includes API parsing/DB/serialization',
                                'limitations': 'Synthetic catalogue and local filesystem. Excludes TCP/TLS, browser, external provider, Docker/PostgreSQL and 100-session NFR load.'}, 'results': {}}
        cases = {'catalogue_filter': '/api/products?size=M&colour=Ngà', 'ai_hybrid_search': '/api/ai/search?q=so%20mi%20linen', 'cart_read': '/api/cart'}
        for name, path in cases.items():
            for _ in range(5):
                assert c.get(path).status_code == 200
            values, statuses = [], []
            for _ in range(50):
                start = time.perf_counter()
                response = c.get(path)
                values.append((time.perf_counter()-start)*1000)
                statuses.append(response.status_code)
            assert all(x == 200 for x in statuses)
            summary['results'][name] = metrics(values, statuses)
        address = c.get('/api/addresses').json()[0]
        values, statuses = [], []
        for i in range(25):
            cart = c.get('/api/cart').json()
            assert c.put('/api/cart', json={'sku': 'AT-01-M-1', 'quantity': 1, 'revision': cart['revision']}).status_code == 200
            q = c.post('/api/checkout/quote', json={'address_id': address['id']}).json()
            payload = {'address_id': address['id'], 'quote_hash': q['quote_hash'], 'revision': q['revision'], 'request_key': f'benchmark-{i:04}'}
            start = time.perf_counter()
            response = c.post('/api/checkout', json=payload)
            elapsed = (time.perf_counter()-start)*1000
            assert response.status_code == 200, response.text
            if i >= 5:
                values.append(elapsed); statuses.append(response.status_code)
        summary['results']['checkout_allocation'] = metrics(values, statuses)
        summary['protocol']['checkout_warmup'] = 5
        target = ROOT / os.getenv('ATELIER_BENCHMARK_OUTPUT', 'evidence/benchmark.json')
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        c.close()
        app.dependency_overrides.clear()
        engine.dispose()


def datetime_utc():
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).isoformat()


def metrics(values, statuses):
    return {'n': len(values), 'successes': sum(s == 200 for s in statuses), 'min_ms': round(min(values), 3),
            'p50_ms': round(percent(values, 50), 3), 'p95_ms': round(percent(values, 95), 3),
            'max_ms': round(max(values), 3), 'mean_ms': round(statistics.mean(values), 3)}


if __name__ == '__main__':
    main()
