"""Bind the report to actual system evidence and copy browser screenshots."""
from pathlib import Path
import json
import shutil
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[1]
system = root / 'atelier-system'
evidence = system / 'evidence'
benchmark = json.loads((evidence / 'benchmark.json').read_text(encoding='utf-8'))
browser = json.loads((evidence / 'browser-tests.json').read_text(encoding='utf-8'))
tests = ET.parse(evidence / 'backend-tests.xml').getroot()
suites = [tests] if tests.tag == 'testsuite' else tests.findall('testsuite')
passed = sum(int(s.attrib['tests'])-int(s.attrib.get('failures', 0))-int(s.attrib.get('errors', 0))-int(s.attrib.get('skipped', 0)) for s in suites)
assert sum(int(s.attrib.get('failures', 0))+int(s.attrib.get('errors', 0)) for s in suites) == 0
assert browser['stats']['unexpected'] == 0 and browser['stats']['flaky'] == 0
dest = root / 'report/assets/system'
dest.mkdir(exist_ok=True)
for name in ['store-desktop', 'store-mobile', 'product-desktop', 'checkout-desktop', 'order-desktop', 'inventory-desktop', 'reports-desktop', 'finance-desktop']:
    shutil.copy2(evidence / 'screenshots' / (name+'.png'), dest / (name+'.png'))
names = {'catalogue_filter': 'Catalogue filtering', 'ai_hybrid_search': 'Hybrid text search', 'cart_read': 'Owned cart read', 'checkout_allocation': 'Checkout allocation'}
rows = []
for key, values in benchmark['results'].items():
    rows.append(f"{names[key]} & {values['n']} & {values['successes']}/{values['n']} & {values['p50_ms']:.3f} & {values['p95_ms']:.3f}" + r'\\')
table = r'\begin{tabular}{P{.31\linewidth}rrrr}\toprule Operation & Samples & HTTP 200 & p50 ms & p95 ms\\\midrule'+'\n'
table += '\n'.join(rows)+'\n'+r'\bottomrule\end{tabular}'+'\n'
(root / 'report/system-metrics.tex').write_text(table, encoding='utf-8')
(root / 'report/system-evidence.tex').write_text(f'\\newcommand{{\\SystemApiTests}}{{{passed}}}\n\\newcommand{{\\SystemBrowserTests}}{{{browser["stats"]["expected"]}}}\n', encoding='utf-8')
print({'backend_passed': passed, 'browser_passed': browser['stats']['expected'], 'screenshots': 8, 'benchmark_cases': len(rows)})
