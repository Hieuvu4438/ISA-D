from pathlib import Path
import hashlib
import json
import shutil
import zipfile
import pymupdf as fitz

root = Path(__file__).resolve().parents[1]
name = 'tieuluan_V2_03_02_HieuVD_036'
out = root / 'deliverables'
out.mkdir(exist_ok=True)
audit = json.loads((root / 'research/v2-artifact-audit.json').read_text())
assert audit['pdf_sha256'] == hashlib.sha256((root / 'report/main.pdf').read_bytes()).hexdigest()
for target in [root / (name + '.pdf'), out / (name + '.pdf')]:
    shutil.copy2(root / 'report/main.pdf', target)
doc = fitz.open(root / (name + '.pdf'))
doc[0].get_pixmap(matrix=fitz.Matrix(1.2, 1.2)).save(out / 'V2_Cover_Preview.png')
paths = [root / 'README.md', root / 'diagrams/AtelierFashion.vpp']
paths += list((root / 'report').glob('*.tex')) + [p for p in (root / 'report/assets').rglob('*') if p.is_file()]
paths += list((root / 'diagrams').glob('*.png'))
paths += [p for p in (root / 'prototype').glob('*') if p.is_file()]
paths += [root / 'automation' / p for p in ['audit_v2.py', 'package_v2.py', 'FashionPlugin.java', 'plugin.xml', 'fashion-plugin.jar', 'diagram_job.py', 'submit_command.py', 'make_models.py', 'make_design_diagrams.py', 'make_customer_view.py', 'make_search_activity.py', 'make_checkout_swimlane.py']]
paths += [p for p in (root / 'automation').glob('*.tsv') if p.name != 'repair-log.tsv']
paths += [root / 'research' / p for p in ['v2-completion-audit.md', 'v2-artifact-audit.json']]
paths += [root / 'atelier-system/evidence' / p for p in ['backend-tests.xml', 'browser-tests.json', 'benchmark.json']]
archive = out / (name + '_source.zip')
with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as z:
    for path in sorted(set(paths)):
        z.write(path, path.relative_to(root).as_posix())
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for path in paths:
        assert z.read(path.relative_to(root).as_posix()) == path.read_bytes()
    assert all('third_party' not in name and not name.endswith('.pdf') for name in z.namelist())
summary = {p.name: {'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}
           for p in [root / (name + '.pdf'), archive, out / 'V2_Cover_Preview.png']}
(out / 'V2_SHA256.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
assert (root / (name + '.pdf')).read_bytes() == (out / (name + '.pdf')).read_bytes()
print(json.dumps({'pages': len(doc), 'source_entries': len(set(paths)), 'files': summary}, indent=2))
