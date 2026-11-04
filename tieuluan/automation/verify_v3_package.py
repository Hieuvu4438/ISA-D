"""Rebuild the actual delivery ZIP in isolation and compare its rendered text."""
from pathlib import Path
import json
import subprocess
import tempfile
import zipfile
import pymupdf as fitz

root=Path(__file__).resolve().parents[1]
archive=root/'deliverables/tieuluan_V3_03_02_HieuVD_036_source.zip'
scripts=['verify_v3_generated.py','verify_v3_constraints.py','prepare_v3_report.py','make_v3_plates.py']
with tempfile.TemporaryDirectory(prefix='atelier-v3-rebuild-') as temp:
    target=Path(temp)
    with zipfile.ZipFile(archive) as z:z.extractall(target)
    for script in scripts:
        result=subprocess.run(['python','automation/'+script],cwd=target,capture_output=True,text=True)
        assert result.returncode==0,(script,result.stdout,result.stderr)
    result=subprocess.run([str(root/'automation/tectonic/tectonic.exe'),'--keep-logs','report-v3/main.tex'],cwd=target,capture_output=True,text=True)
    assert result.returncode==0,result.stderr
    with fitz.open(root/'report-v3/main.pdf') as before,fitz.open(target/'report-v3/main.pdf') as after:
        assert len(before)==len(after)==129
        assert [p.get_text() for p in before]==[p.get_text() for p in after]
    result=subprocess.run(['python','automation/audit_v3.py'],cwd=target,capture_output=True,text=True)
    assert result.returncode==0,(result.stdout,result.stderr)
record={'extracted_zip_rebuild':'passed','executed_scripts':scripts+['tectonic','audit_v3.py'],
        'rebuilt_pages':129,'all_pdf_page_text_identical':True,'temporary_rebuild_cleaned':True}
(root/'deliverables/V3_rebuild_verification.json').write_text(json.dumps(record,indent=2))
print(json.dumps(record,indent=2))
