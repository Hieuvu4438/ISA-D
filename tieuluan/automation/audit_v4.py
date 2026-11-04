"""Audit current V4 document/source/execution evidence against the supplied scope.

Layout/content review is separately required; passing this script is not itself
proof of semantic correctness or production readiness.
"""
from pathlib import Path
import hashlib
import json
import re
import sqlite3
import subprocess
import unicodedata
import xml.etree.ElementTree as ET
import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SYSTEM = ROOT / 'atelier-system'
REPORT = ROOT / 'report-v4'
EVIDENCE = SYSTEM / 'evidence/v4'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    pdf = REPORT / 'main.pdf'; document = pymupdf.open(pdf)
    pages = [unicodedata.normalize('NFKC', p.get_text()) for p in document]
    text = '\n'.join(pages); flat = re.sub(r'\s+', ' ', text)
    assert all(x in pages[0] for x in ['VERSION 4', 'Vu Dinh Hieu', 'B23DCCE036', 'Tran Dinh Que'])
    assert document.metadata['title'].endswith('Version 4') and '??' not in text
    assert len(document) > len(pymupdf.open(ROOT / 'tieuluan_V3_03_02_HieuVD_036.pdf'))
    for prefix, count in [('FR',20),('NFR',9),('BR',15),('UC',21),('AI',5)]:
        for i in range(1,count+1): assert f'{prefix}{i:02}' in text, (prefix,i)
    for heading in ['4.1 Class Diagram in Analysis','4.2 Data Model','4.3 Class Diagram in Design',
                    '4.4 Layers, Classes and Relationships','4.5 Generate Code from the Layered Design',
                    'Implementation: Code, Database, and Running Results',
                    'Source delivery and executable architecture','Class diagram and corresponding code',
                    'Data model and corresponding executable database','Code of the main functions through the layers',
                    'Quote consent and atomic checkout','Payment event and durable provider execution',
                    'Inspection, stock restoration and original refund entitlement',
                    'Executed tests and measured API timings','Persisted results and API contract',
                    'AI for Fashion Ecommerce','Traceability and Validation','References']:
        assert heading in flat, heading
    for name in ['requirements.tex','analysis.tex','models.tex','design.tex','data-relations.tex','ai.tex']:
        assert (REPORT/name).read_bytes() == (ROOT/'report-v3'/name).read_bytes(), ('V3 baseline changed',name)
    baseline = json.loads((ROOT/'deliverables/V3_SHA256.json').read_text())
    assert sha(ROOT/'tieuluan_V3_03_02_HieuVD_036.pdf') == baseline['tieuluan_V3_03_02_HieuVD_036.pdf']['sha256']
    assert not re.search(r'undefined|LaTeX Error|Overfull', (REPORT/'main.log').read_text(errors='replace'))
    outside=[]
    for i,page in enumerate(document):
        # Extracted text/link coordinates are unrotated, including landscape
        # pages represented with /Rotate 90. Compare with that coordinate box.
        bounds=pymupdf.Rect(0,0,page.cropbox.width,page.cropbox.height)
        for x0,y0,x1,y1,word,*_ in page.get_text('words'):
            if min(x0,y0)<-1 or x1>bounds.width+1 or y1>bounds.height+1:outside.append((i+1,word))
        for link in page.get_links():
            rect=link['from']
            if not (bounds + (-1,-1,1,1)).contains(rect):outside.append((i+1,'link'))
    assert not outside,outside[:20]
    # Actual native project storage, not merely an old export-count record.
    with sqlite3.connect((ROOT/'diagrams/AtelierFashion.vpp').as_uri()+'?mode=ro',uri=True) as db:
        assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
        native=db.execute('SELECT ID, NAME FROM DIAGRAM').fetchall()
    assert len(native)==28
    audit_ids={line.split('\t')[1] for line in (ROOT/'research/native-model-audit.tsv').read_text().splitlines() if line.startswith('DIAGRAM\t')}
    assert {row[0] for row in native}==audit_ids
    plate_pages=[i+1 for i,p in enumerate(document) if p.rect.width>900 or p.rect.height>1000]
    assert len(plate_pages)==10
    image_signatures=set()
    for page in document:
        for entry in page.get_images():
            pix=pymupdf.Pixmap(document,entry[0])
            if pix.n==3:image_signatures.add((pix.width,pix.height,hashlib.sha256(pix.samples).hexdigest()))
    diagram_keys=re.findall(r'\\(?:landdiagram|platediagram)\{([^}]+)\}',(REPORT/'design.tex').read_text())
    assert len(set(diagram_keys))==14
    expected_images=[ROOT/'diagrams'/f'{key}.png' for key in diagram_keys]+[REPORT/'assets/database-order-lines.png']
    expected_images+=list((EVIDENCE/'screenshots').glob('*.png'))
    assert len(list((EVIDENCE/'screenshots').glob('*.png')))==12
    for path in expected_images:
        with Image.open(path) as im:
            rgb=im.convert('RGB'); signature=(rgb.width,rgb.height,hashlib.sha256(rgb.tobytes()).hexdigest())
        assert signature in image_signatures, ('not embedded unchanged',path.name)
    suites=ET.parse(EVIDENCE/'backend-tests.xml').getroot().findall('testsuite')
    assert sum(int(s.attrib['tests']) for s in suites)==25
    assert not sum(int(s.attrib.get(k,0)) for s in suites for k in ['failures','errors','skipped'])
    test_names={c.attrib['name'] for s in suites for c in s.findall('testcase')}
    for name in ['test_last_unit_concurrent_checkout','test_multiline_shortage_rolls_back_all',
                 'test_delivered_return_inspection_refund_and_review','test_signed_stripe_callback_deduplicates_durable_receipt',
                 'test_rbac_csrf_and_cross_customer_ownership','test_exchange_allocation_and_dispatch']:
        assert name in test_names
    browser=json.loads((EVIDENCE/'browser-tests.json').read_text())
    assert browser['stats']['expected']==6
    assert browser['stats']['unexpected']==browser['stats']['flaky']==browser['stats']['skipped']==0
    commands=json.loads((EVIDENCE/'commands.json').read_text())['commands']
    assert {c['name'] for c in commands}=={'backend','frontend-build','browser','benchmark','schema','dependency-audit'}
    for command in commands:
        assert command['exit_code']==0
        assert sha(EVIDENCE/(command['name']+'.log'))==command['log_sha256']
    dependency=json.loads((EVIDENCE/'dependency-audit.log').read_text())
    assert dependency['metadata']['vulnerabilities']['total']==0
    schema=json.loads((EVIDENCE/'schema.json').read_text())
    assert schema['orm_migration_exact_match'] and schema['tables']==31 and schema['foreign_keys']==36
    assert schema['migration_revision']=='0001' and schema['integrity_check']=='ok' and not schema['foreign_key_violations']
    snapshot=json.loads((EVIDENCE/'database-snapshot.json').read_text())
    assert len(snapshot['tables'])==31 and snapshot['integrity']=='ok' and not snapshot['foreign_key_violations']
    assert snapshot['queries']['Saved order, original SKU and verified mock payment']['rows'][0]['status']=='Delivered'
    implementation=json.loads((EVIDENCE/'implementation.json').read_text())
    assert implementation['design_classes_mapped']==18 and implementation['all_mapping_symbols_exist']
    assert implementation['openapi_matches_source_and_http'] and implementation['openapi_paths']==62
    for path,entry in implementation['source_files'].items():assert sha(SYSTEM/path)==entry['sha256'],path
    manifest=json.loads((REPORT/'snippet-manifest.json').read_text())
    assert len(manifest)==14
    for item in manifest:
        assert sha(SYSTEM/item['source'])==item['source_sha256']
        lines=(SYSTEM/item['source']).read_text(encoding='utf-8').splitlines()
        expected=('\n'.join(lines[item['first_line']-1:item['last_line']])+'\n').encode('ascii','backslashreplace')
        assert expected==(REPORT/'snippets'/f"{item['label']}.txt").read_bytes()
        assert hashlib.sha256(expected).hexdigest()==item['excerpt_sha256']
    bench=json.loads((EVIDENCE/'benchmark.json').read_text())
    assert all(x['successes']==x['n'] for x in bench['results'].values())
    for metrics in bench['results'].values():
        assert f"{metrics['p50_ms']:.3f}" in text and f"{metrics['p95_ms']:.3f}" in text
    delivery=json.loads((ROOT/'research/v4-source-delivery.json').read_text())
    for path,digest in delivery['files'].items():assert sha(SYSTEM/path)==digest,path
    remote=subprocess.check_output(['git','ls-remote',delivery['repository']+'.git','refs/heads/main'],text=True).split()[0]
    assert remote==delivery['commit']
    ci=json.loads((ROOT/'research/v4-github-ci.json').read_text())
    assert ci['head_sha']==remote and ci['status']=='completed' and ci['conclusion']=='success', 'Latest source revision CI not yet verified'
    assert any(delivery['commit'] in link.get('uri','') for page in document for link in page.get_links())
    result={'status':'passed','pdf_pages':len(document),'pdf_sha256':sha(pdf),'a3_pdf_pages':plate_pages,
            'native_diagrams':len(native),'retained_baseline_sources':True,'embedded_unchanged_images':len(expected_images),
            'source_snippets':len(manifest),'design_classes_mapped':18,'schema_tables':31,'foreign_keys':36,
            'backend_passed':25,'browser_passed':6,'command_exit_codes':[c['exit_code'] for c in commands],
            'source_repository':delivery['repository'],'source_commit':remote,
            'github_ci':ci['html_url'],
            'visual_review':'separately recorded in research/v4-completion-audit.md'}
    (ROOT/'research/v4-artifact-audit.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
