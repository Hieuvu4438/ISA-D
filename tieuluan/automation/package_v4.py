"""Package audited V4 PDF + editable report and application sources."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import sys
import zipfile

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'deliverables'
NAME='tieuluan_V4_03_02_HieuVD_036'
SKIP={'node_modules','dist','__pycache__','.pytest_cache','.venv','test-results','playwright-report','.git','.delivery'}


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def include(path,directory):
    relative=path.relative_to(ROOT/directory)
    if set(relative.parts)&SKIP:return False
    if path.name=='.env' or (path.name.startswith('.env.') and path.name!='.env.example') or path.name.startswith('.local-processes'):return False
    if path.suffix in {'.aux','.out','.toc','.lof','.lot','.pyc','.tsbuildinfo','.bak'} or path.name=='main.pdf':return False
    if path.suffix=='.log' and directory!='atelier-system':return False
    if directory=='atelier-system' and (path.suffix in {'.db','.sqlite','.sqlite3'} or '.db-' in path.name):return False
    return True


def main():
    audit=json.loads((ROOT/'research/v4-artifact-audit.json').read_text())
    assert audit['status']=='passed' and sha(ROOT/'report-v4/main.pdf')==audit['pdf_sha256']
    OUT.mkdir(exist_ok=True)
    for target in [ROOT/(NAME+'.pdf'),OUT/(NAME+'.pdf')]:shutil.copy2(ROOT/'report-v4/main.pdf',target)
    result=subprocess.run([sys.executable,str(ROOT/'atelier-system/scripts/package_system.py')],text=True,capture_output=True)
    assert result.returncode==0,result.stderr
    paths=[ROOT/'README.md',ROOT/'README_V4.md',ROOT/'README_V3.md',ROOT/'.gitattributes',ROOT/'.gitignore',ROOT/'diagrams/AtelierFashion.vpp',ROOT/'tieuluan_V3_03_02_HieuVD_036.pdf',OUT/'V3_SHA256.json']
    for directory in ['report-v4','report-v3','database-v3','design-v3','generated-v3','prototype','atelier-system']:
        paths += [p for p in (ROOT/directory).rglob('*') if p.is_file() and include(p,directory)]
    paths+=list((ROOT/'diagrams').glob('*.png'))
    paths+=list((ROOT/'automation').glob('*.py'))
    paths+=list((ROOT/'automation').glob('*.tsv'))
    paths=[p for p in paths if p.name not in {'job.tsv','repair-log.tsv'}]
    paths += [ROOT/'automation'/name for name in ['v4-implementation-code.tex','requirements-v3.txt','requirements-v4.txt','FashionPlugin.java','plugin.xml','fashion-plugin.jar']]
    paths += [ROOT/'research'/name for name in ['native-model-audit.tsv','v3-artifact-audit.json','v3-completion-audit.md','v4-artifact-audit.json','v4-requirements.md','v4-completion-audit.md','v4-source-delivery.json']]
    if (ROOT/'research/v4-github-ci.json').exists():paths.append(ROOT/'research/v4-github-ci.json')
    paths=sorted(set(paths))
    target=OUT/(NAME+'_source.zip')
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as archive:
        for path in paths:
            assert path.is_file(),path
            archive.write(path,path.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(target) as archive:
        assert archive.testzip() is None
        entries=archive.namelist()
        for path in paths:assert archive.read(path.relative_to(ROOT).as_posix())==path.read_bytes()
        for required in ['report-v4/main.tex','report-v4/implementation-code.tex','report-v4/snippet-manifest.json','report-v4/plates/27-layered-classes.pdf',
                         'diagrams/AtelierFashion.vpp','design-v3/model.json','generated-v3/atelier_design/domain.py','database-v3/atelier_v3_schema.db',
                         'atelier-system/frontend/package-lock.json','atelier-system/backend/app/services.py','atelier-system/evidence/v4/commands.json',
                         'automation/prepare_v4_report.py','automation/audit_v4.py','automation/package_v4.py','automation/verify_v4_package.py']:
            assert required in entries,required
        assert not any('third_party/' in n or '/node_modules/' in n or '/.delivery/' in n or n.endswith('/.env') for n in entries)
    assert (ROOT/(NAME+'.pdf')).read_bytes()==(OUT/(NAME+'.pdf')).read_bytes()==(ROOT/'report-v4/main.pdf').read_bytes()
    artifacts=[OUT/(NAME+'.pdf'),target,OUT/'Atelier_Fashion_System_V4_HieuVD_036.zip']
    manifest={p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in artifacts}
    (OUT/'V4_SHA256.json').write_text(json.dumps(manifest,indent=2))
    record={'zip_crc':'passed','all_entries_equal_current_files':True,'required_paths':'passed','source_entries':len(paths),'files':manifest}
    (OUT/'V4_package_verification.json').write_text(json.dumps(record,indent=2))
    print(json.dumps(record,indent=2))


if __name__=='__main__':main()
