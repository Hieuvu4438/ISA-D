"""Extract and rebuild the submitted source in an isolated temporary directory."""
from pathlib import Path
import hashlib
import json
import subprocess
import tempfile
import zipfile
import pymupdf

ROOT=Path(__file__).resolve().parents[1]
ARCHIVE=ROOT/'deliverables/tieuluan_V4_03_02_HieuVD_036_source.zip'


def fingerprints(document):
    pages=[]
    for page in document:
        # Full text/geometry and image pixels, independent of PDF timestamps.
        images=[]
        for entry in page.get_images():
            pix=pymupdf.Pixmap(document,entry[0])
            images.append((pix.width,pix.height,hashlib.sha256(pix.samples).hexdigest()))
        pages.append({'text':page.get_text(),'size':tuple(page.rect),'images':sorted(images)})
    return pages


def main():
    with tempfile.TemporaryDirectory(prefix='atelier-v4-rebuild-') as folder:
        work=Path(folder)
        with zipfile.ZipFile(ARCHIVE) as archive:
            assert archive.testzip() is None
            for name in archive.namelist():
                assert not name.startswith(('/', '\\')) and '..' not in Path(name).parts
            archive.extractall(work)
        compiler=ROOT/'automation/tectonic/tectonic.exe'
        command=[str(compiler),'--keep-logs','main.tex'] if compiler.exists() else ['tectonic','--keep-logs','main.tex']
        result=subprocess.run(command,cwd=work/'report-v4',text=True,capture_output=True,encoding='utf-8',errors='replace')
        assert result.returncode==0,result.stdout[-2000:]+result.stderr[-2000:]
        expected=pymupdf.open(ROOT/'report-v4/main.pdf');actual=pymupdf.open(work/'report-v4/main.pdf')
        assert fingerprints(expected)==fingerprints(actual),'Rebuilt PDF differs in text, page geometry or image content'
        record={'status':'passed','archive_sha256':hashlib.sha256(ARCHIVE.read_bytes()).hexdigest(),
                'isolated_source_extraction':True,'compiler_exit_code':result.returncode,'pdf_pages':len(actual),
                'all_page_text_geometry_and_image_pixels_equal':True,
                'note':'PDF container bytes may differ through metadata; every page content fingerprint matched.'}
        expected.close();actual.close()
        (ROOT/'deliverables/V4_rebuild_verification.json').write_text(json.dumps(record,indent=2))
        print(json.dumps(record,indent=2))


if __name__=='__main__':main()
