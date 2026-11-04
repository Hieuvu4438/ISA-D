"""Artifact checks for the V2 report; does not assert unexecuted application tests."""
from pathlib import Path
import hashlib
import json
import re
import unicodedata
import pymupdf as fitz

ROOT = Path(__file__).resolve().parents[1]
doc = fitz.open(ROOT / 'report/main.pdf')
texts = [unicodedata.normalize('NFKC', p.get_text()) for p in doc]
text = '\n'.join(texts)
source = '\n'.join(p.read_text(encoding='utf-8') for p in (ROOT / 'report').glob('*.tex'))
assert 'VERSION 2' in texts[0]
assert all(s in texts[0] for s in ['Vu Dinh Hieu', 'B23DCCE036', 'Tran Dinh Que'])
baseline = ROOT / 'tieuluan_V1_03_02_HieuVD_036.pdf'
assert len(doc) > (len(fitz.open(baseline)) if baseline.is_file() else 72)
for s in ['Requirements Identification', 'Requirements Analysis', 'System Design',
          'AI for Fashion Ecommerce', 'Traceability and Validation',
          'Operational Decisions', 'Sources and Assumption Register', 'References']:
    assert s in re.sub(r'\s+', ' ', text), s
# Check full rendered text, PDF metadata and source, not merely bibliography entries.
for pattern in [r'third[\s_\\-]*party', r'student\s+(?:reports?|samples?)',
                r'supplied\s+(?:examples?|reports?|files)', r'NguyenDD', r'QuynhLN',
                r'Chu\s+Tuyet\s+Nhi', r'Ph.ng\s+Thu', r'L[eê]\s+Nh',
                r'tieuluan[_\\\w.]+\.pdf']:
    assert not re.search(pattern, text + '\n' + source + str(doc.metadata), re.I), pattern
assert '??' not in text
assert not re.search(r'Overfull|undefined|LaTeX Error', (ROOT / 'report/main.log').read_text(errors='replace'))
outside = []
for i, page in enumerate(doc):
    for word in page.get_text('words'):
        # Text extraction uses unrotated crop coordinates, including landscape pages.
        if word[0] < 0 or word[1] < 0 or word[2] > page.cropbox.width + 1 or word[3] > page.cropbox.height + 1:
            outside.append((i + 1, word[4]))
assert not outside, outside
keys = re.findall(r'\\(?:landdiagram|diagram)\{([^}]+)\}', source)
assert len(keys) == len(set(keys)) == 18
for key in keys:
    assert (ROOT / 'diagrams' / (key + '.png')).is_file(), key
image_pages = [i + 1 for i, p in enumerate(doc) if i and p.get_images()]
ui_keys = re.findall(r'\\systemshot\{([^}]+)\}', source)
ui_keys += [x for x in re.findall(r'\{assets/system/([^}]+)\.png\}', source) if not x.startswith('#')]
assert len(ui_keys) == len(set(ui_keys)) == 7
assert len(image_pages) == 18+len(ui_keys), image_pages
# Confirm the browser captures embedded in the PDF match the supplied PNG pixels.
from PIL import Image
embedded_pixels = set()
for page in doc:
    for item in page.get_images():
        pix = fitz.Pixmap(doc, item[0])
        if pix.n == 3:
            embedded_pixels.add((pix.width, pix.height, hashlib.sha256(pix.samples).hexdigest()))
for name in ui_keys:
    path = ROOT / 'report/assets/system' / (name+'.png')
    with Image.open(path) as image:
        rgb = image.convert('RGB')
        signature = (rgb.width, rgb.height, hashlib.sha256(rgb.tobytes()).hexdigest())
    assert signature in embedded_pixels, ('Screenshot missing/mismatched', name)
assert 'fig:ai-pipeline' in source and 'Proposed advisory discovery pipeline' in text
assert (ROOT / 'diagrams/AtelierFashion.vpp').stat().st_size > 10000
for prefix, count in [('FR', 20), ('NFR', 9), ('BR', 15), ('UC', 21), ('AI', 5)]:
    for i in range(1, count + 1):
        assert f'{prefix}{i:02}' in text, (prefix, i)
results = json.loads((ROOT / 'prototype/results.json').read_text(encoding='utf-8'))
assert results['catalogue_size'] == 18 and results['query_count'] == 12
assert all(results['checks'].values())
for name, digest in results['dataset_sha256'].items():
    assert hashlib.sha256((ROOT / 'prototype' / name).read_bytes()).hexdigest() == digest
queries = json.loads((ROOT / 'prototype/queries.json').read_text(encoding='utf-8'))
catalogue = json.loads((ROOT / 'prototype/catalogue.json').read_text(encoding='utf-8'))
eligible = {p['id']: p for p in catalogue if p['active'] and p['stock'] > 0}
for method, values in results['results'].items():
    recalls, rrs = [], []
    for fixture, actual in zip(queries, values['queries'], strict=True):
        assert fixture['text'] == actual['query']
        ranking = actual['ranking']
        assert len(ranking) <= 3 and len(ranking) == len(set(ranking))
        assert all(p in eligible for p in ranking)
        if 'max_price' in fixture:
            assert all(eligible[p]['price'] <= fixture['max_price'] for p in ranking)
        relevant = set(fixture['relevant'])
        recalls.append(len(set(ranking) & relevant) / len(relevant))
        rrs.append(next((1 / (j+1) for j, p in enumerate(ranking) if p in relevant), 0))
    assert abs(sum(recalls) / len(queries) - values['recall_at_3']) < 1e-12
    assert abs(sum(rrs) / len(queries) - values['mrr_at_3']) < 1e-12
    assert f"{values['recall_at_3']:.3f}" in text and f"{values['mrr_at_3']:.3f}" in text
    assert f"{method.upper()} & {values['recall_at_3']:.3f} & {values['mrr_at_3']:.3f}" in source
assert all(p in eligible and p != 'P01' for p in results['recommendations_for_P01'])
output = {'pages': len(doc), 'image_figure_pages': image_pages, 'browser_screenshot_figures': ui_keys,
          'uml_diagrams': len(keys), 'additional_ai_vector_figures': 1,
          'identity_and_version': True, 'excluded_material_mentions': 0,
          'unresolved_references': 0, 'text_outside_page': outside,
          'compile_overfull_boxes': 0, 'experiment_checks': results['checks'],
          'experiment_metrics_independently_recalculated': True,
          'pdf_sha256': hashlib.sha256((ROOT / 'report/main.pdf').read_bytes()).hexdigest()}
import xml.etree.ElementTree as ET
tests = ET.parse(ROOT / 'atelier-system/evidence/backend-tests.xml').getroot()
suites = [tests] if tests.tag == 'testsuite' else tests.findall('testsuite')
assert sum(int(s.attrib.get('failures', 0))+int(s.attrib.get('errors', 0)) for s in suites) == 0
assert sum(int(s.attrib['tests']) for s in suites) == 25
browser = json.loads((ROOT / 'atelier-system/evidence/browser-tests.json').read_text(encoding='utf-8'))
assert browser['stats']['expected'] == 4 and browser['stats']['unexpected'] == 0
benchmark = json.loads((ROOT / 'atelier-system/evidence/benchmark.json').read_text(encoding='utf-8'))
for values in benchmark['results'].values():
    assert values['successes'] == values['n']
    for metric in ['p50_ms', 'p95_ms']:
        assert f"{values[metric]:.3f}" in text
assert 'System Implementation, Interface' in re.sub(r'\s+', ' ', text)
output['implementation_evidence'] = {'backend_tests': 25, 'browser_tests': 4, 'benchmark_cases': 4}
(ROOT / 'research/v2-artifact-audit.json').write_text(json.dumps(output, indent=2), encoding='utf-8')
print(json.dumps(output, indent=2))
