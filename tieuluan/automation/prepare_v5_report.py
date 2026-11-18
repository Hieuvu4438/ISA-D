"""Prepare print-size native UML plates and measured results for the V5 report."""

import hashlib
import json
from pathlib import Path
import re
from xml.etree import ElementTree

from PIL import Image
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib.units import mm
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / 'report-v5'
EVIDENCE = ROOT / 'atelier-system/evidence/v5'


def plates():
    inputs = (REPORT / 'interactions.tex').read_text(encoding='utf-8')
    clips = re.findall(r'\\platediagram\{([^}]+)\}\{([^}]+)\}\{([^}]+)\}', inputs)
    assert len(clips) == 7
    for key, caption, _label in clips:
        path = ROOT / 'diagrams' / f'{key}.png'
        with Image.open(path) as source:
            iw, ih = source.size
        paper = landscape(A3)
        width, height = paper
        target = REPORT / 'plates' / f'{key}.pdf'
        pdf = canvas.Canvas(str(target), pagesize=paper, invariant=True)
        pdf.setTitle(caption)
        pdf.setAuthor('Vu Dinh Hieu - B23DCCE036')
        pdf.setFont('Helvetica-Bold', 16)
        y = height - 36 * mm
        for line in simpleSplit(caption, 'Helvetica-Bold', 16, width - 40 * mm):
            pdf.drawString(20 * mm, y, line)
            y -= 20
        scale = min((width - 40 * mm) / iw, (y - 29 * mm) / ih)
        dw, dh = iw * scale, ih * scale
        pdf.drawImage(str(path), (width - dw) / 2, y - 7 * mm - dh, dw, dh)
        pdf.setFont('Helvetica', 10)
        pdf.drawString(20 * mm, 15 * mm, 'Atelier Fashion | Version 5 | Native Visual Paradigm interaction')
        pdf.save()


def results():
    commands = json.loads((EVIDENCE / 'commands.json').read_text())
    assert [entry['name'] for entry in commands] == ['backend', 'frontend-build', 'browser', 'benchmark', 'schema']
    for entry in commands:
        path = EVIDENCE / (entry['name'] + '.log')
        assert entry['exit_code'] == 0
        assert hashlib.sha256(path.read_bytes()).hexdigest() == entry['log_sha256']
    suite = ElementTree.parse(EVIDENCE / 'backend-tests.xml').find('testsuite')
    assert all(int(suite.get(key, '0')) == 0 for key in ('errors', 'failures', 'skipped'))
    expected_properties = {'new_checkout_trace', 'replay_trace', 'payment_worker_trace', 'rollback_observation'}
    assert expected_properties <= {prop.get('name') for prop in suite.findall('.//property')}
    browser = json.loads((EVIDENCE / 'browser-tests.json').read_text(encoding='utf-8'))
    assert not browser['errors'] and not any(browser['stats'][key] for key in ('unexpected', 'flaky', 'skipped'))
    schema = json.loads((EVIDENCE / 'schema.json').read_text())
    assert schema['orm_migration_exact_match'] and schema['integrity_check'] == 'ok' and not schema['foreign_key_violations']
    benchmark = json.loads((EVIDENCE / 'benchmark.json').read_text())
    protocol = benchmark['protocol']
    for values in benchmark['results'].values():
        assert values['n'] == values['successes']

    names = {'catalogue_filter': 'Filtered catalogue', 'ai_hybrid_search': 'Hybrid text search',
             'cart_read': 'Cart read', 'checkout_allocation': 'Checkout allocation'}
    rows = '\n'.join(
        f"{names[key]} & {value['n']} & {value['p50_ms']:.2f} & {value['p95_ms']:.2f} " + r'\\'
        for key, value in benchmark['results'].items()
    )
    date = commands[0]['started_at_utc'].split('T')[0]
    prose = (
        f"On {date}, {suite.get('tests')} backend cases passed, including the two checkout interaction tests. "
        f"The TypeScript/Vite production build succeeded and {browser['stats']['expected']} Chrome scenarios passed. "
        f"The SQLite migration and ORM agreed on {schema['tables']} tables and {schema['foreign_keys']} foreign keys. "
        "Integrity check returned ok and the foreign-key check found zero violations. "
        r"Command logs, JUnit, browser JSON, schema, benchmark and captures are in \path{atelier-system/evidence/v5/}."
        '\n\n'
        f"The benchmark uses a single local ASGI client and SQLite with "
        f"{protocol['catalogue_products']} synthetic products and {protocol['variants']} variants. "
        "The timed calls include parsing, database access and serialization. Browser work, networking, "
        "external providers and the production load target are outside this protocol.\n"
    )
    table = r"""
\begin{table}[H]
\centering
\begin{tabular}{lrrr}
\toprule Operation & Requests & Median (ms) & P95 (ms) \\\midrule
""" + rows + r"""
\bottomrule
\end{tabular}
\caption{Version 5 local API timings.}
\end{table}
"""
    (REPORT / 'v5-run-results.tex').write_text(prose + table, encoding='utf-8')


if __name__ == '__main__':
    plates()
    results()
