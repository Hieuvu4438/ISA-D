"""Package only the verified V3 report and reproducible supporting sources."""
from pathlib import Path
import hashlib
import json
import shutil
import zipfile

root=Path(__file__).resolve().parents[1]
out=root/'deliverables';out.mkdir(exist_ok=True)
name='tieuluan_V3_03_02_HieuVD_036'
audit=json.loads((root/'research/v3-artifact-audit.json').read_text())
pdf=root/'report-v3/main.pdf'
assert audit['structural_status']=='passed'
assert hashlib.sha256(pdf.read_bytes()).hexdigest()==audit['pdf_sha256']
for target in [root/(name+'.pdf'),out/(name+'.pdf')]:shutil.copy2(pdf,target)
paths=[root/'README_V3.md',root/'diagrams/AtelierFashion.vpp',root/'tieuluan_V2_03_02_HieuVD_036.pdf']
for directory in ['report','report-v3','database-v3','design-v3','generated-v3','prototype','atelier-system']:
    for p in (root/directory).rglob('*'):
        if not p.is_file():continue
        parts=p.relative_to(root/directory).parts
        if any(x in ['node_modules','__pycache__','.venv','.git','.pytest_cache','dist','test-results','playwright-report'] for x in parts):continue
        if p.name=='.env' or (p.name.startswith('.env.') and p.name!='.env.example'):continue
        if p.suffix in ['.pyc','.log','.aux','.out','.toc','.lof','.lot','.bak']:continue
        if p.name=='main.pdf':continue
        if directory=='atelier-system' and p.suffix in ['.db','.sqlite','.sqlite3']:continue
        paths.append(p)
paths+=list((root/'diagrams').glob('*.png'))
paths+=list((root/'automation').glob('*v3*.py'))
paths+=[root/'automation'/n for n in ['requirements-v3.txt','FashionPlugin.java','plugin.xml','fashion-plugin.jar','diagram_job.py','submit_command.py','await_job.py']]
paths += [p for p in (root/'automation').glob('*.tsv') if p.name not in ['job.tsv','repair-log.tsv']]
paths += [root/'research'/n for n in ['v3-completion-audit.md','v3-artifact-audit.json','native-model-audit.tsv','v2-completion-audit.md','v2-artifact-audit.json']]
paths=sorted(set(paths))
for p in paths:assert p.is_file(),p
archive=out/(name+'_source.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for p in paths:z.write(p,p.relative_to(root).as_posix())
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for p in paths:assert z.read(p.relative_to(root).as_posix())==p.read_bytes()
    entries=z.namelist()
    for required in ['report/main.tex','report/design.tex','report-v3/main.tex','report-v3/design.tex','report-v3/plates/27-layered-classes.pdf','diagrams/AtelierFashion.vpp','database-v3/atelier_v3_schema.db','design-v3/model.json','generated-v3/atelier_design/domain.py','atelier-system/backend/app/models.py','automation/audit_v3.py','README_V3.md']:
        assert required in entries,required
    assert not any('third_party' in n or '/node_modules/' in n or n.endswith('/.env') for n in entries)
summary={p.name:{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in [root/(name+'.pdf'),archive]}
assert pdf.read_bytes()==(out/(name+'.pdf')).read_bytes()==(root/(name+'.pdf')).read_bytes()
(out/'V3_SHA256.json').write_text(json.dumps(summary,indent=2))
record={'zip_crc':'passed','every_entry_equals_source':True,'required_paths':'passed','entries':len(paths),'files':summary}
(out/'V3_package_verification.json').write_text(json.dumps(record,indent=2))
print(json.dumps(record,indent=2))
