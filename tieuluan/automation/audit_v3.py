"""Verify V3 artifact coverage against the actual PDF, native model and outputs.

Visual review is recorded separately: structural checks cannot certify layout.
"""
from pathlib import Path
import hashlib
import json
import re
import sqlite3
import unicodedata
import pymupdf as fitz
from PIL import Image

root=Path(__file__).resolve().parents[1]
doc=fitz.open(root/'report-v3/main.pdf')
texts=[unicodedata.normalize('NFKC',p.get_text()) for p in doc]
text='\n'.join(texts);flat=re.sub(r'\s+',' ',text)
source=(root/'report-v3/design.tex').read_text()
assert 'VERSION 3' in texts[0]
for token in ['Vu Dinh Hieu','B23DCCE036','Tran Dinh Que']:assert token in texts[0]
assert 'Version 3' in doc.metadata['title']
assert len(doc)>len(fitz.open(root/'tieuluan_V2_03_02_HieuVD_036.pdf'))
assert '??' not in text
for heading in ['4.1 Class Diagram in Analysis','4.2 Data Model','4.3 Class Diagram in Design','4.4 Layers, Classes and Relationships','4.5 Generate Code from the Layered Design']:
    assert heading in flat,heading
for prefix,count in [('FR',20),('NFR',9),('BR',15),('UC',21),('AI',5)]:
    for i in range(1,count+1):assert f'{prefix}{i:02}' in text,(prefix,i)
for heading in ['AI for Fashion Ecommerce','Operational Decisions','Supplemental Transaction and Deployment Design','References']:
    assert heading in flat,heading
for foreign_name in ['QuynhLN','ABC Fashion','B23DCCE081']:assert foreign_name not in text
outside=[]
for i,page in enumerate(doc):
    for x0,y0,x1,y1,word,*_ in page.get_text('words'):
        if min(x0,y0)<-1 or x1>page.cropbox.width+1 or y1>page.cropbox.height+1:outside.append((i+1,word))
assert not outside,outside
log=(root/'report-v3/main.log').read_text(errors='replace')
assert not re.search(r'undefined|LaTeX Error|Overfull',log), 'Unresolved references or text overflow'
native=(root/'research/native-model-audit.tsv').read_text()
assert len([l for l in native.splitlines() if l.startswith('DIAGRAM\t')])==28
assert (root/'diagrams/AtelierFashion.vpp').stat().st_size>1000000
keys=re.findall(r'\\(?:landdiagram|platediagram)\{([^}]+)\}',source)
assert len(keys)==14 and len(set(keys))==14,keys
signatures=set()
for page in doc:
    for entry in page.get_images():
        pix=fitz.Pixmap(doc,entry[0])
        if pix.n==3:signatures.add((pix.width,pix.height,hashlib.sha256(pix.samples).hexdigest()))
image_evidence={}
for key in keys+['database-screen']:
    path=root/('report-v3/assets/database-order-lines.png' if key=='database-screen' else f'diagrams/{key}.png')
    with Image.open(path) as im:
        rgb=im.convert('RGB');signature=(rgb.width,rgb.height,hashlib.sha256(rgb.tobytes()).hexdigest())
    assert signature in signatures,('PNG not embedded unchanged',key)
    image_evidence[key]=hashlib.sha256(path.read_bytes()).hexdigest()
plates=[i+1 for i,p in enumerate(doc) if p.rect.width>900 or p.rect.height>1000]
assert len(plates)==10
with sqlite3.connect(root/'database-v3/atelier_v3_schema.db') as db:
    tables=[r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")]
    assert len(tables)==31
    assert sum(len(db.execute(f'PRAGMA foreign_key_list("{t}")').fetchall()) for t in tables)==36
    assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
    assert not db.execute('PRAGMA foreign_key_check').fetchall()
constraints=json.loads((root/'database-v3/constraint-tests.json').read_text())
assert len(constraints['negative_cases'])==7 and all(c['result']=='rejected' for c in constraints['negative_cases'])
code=json.loads((root/'generated-v3/verification.json').read_text())
assert code['status']=='passed' and code['model_code_parity']=={'classes':18,'methods':27}
generation=json.loads((root/'generated-v3/generation-manifest.json').read_text())
assert generation['model_sha256']==hashlib.sha256((root/'design-v3/model.json').read_bytes()).hexdigest()
for path,digest in generation['files'].items():assert hashlib.sha256((root/path).read_bytes()).hexdigest()==digest
out={'pdf_pages':len(doc),'a3_pdf_pages':plates,'pdf_sha256':hashlib.sha256((root/'report-v3/main.pdf').read_bytes()).hexdigest(),
     'native_diagrams':28,'schema':{'tables':31,'foreign_keys':36,'negative_constraint_cases':7},
     'generated_code':code,'embedded_unchanged_images':image_evidence,
     'coverage':{'4.1':'four native analysis views + responsibilities/multiplicities',
                 '4.2':'six relational views + full relationship inventory + executed DDL + actual screenshot',
                 '4.3':'three native typed class views + operations + analysis refinement explanation',
                 '4.4':'native 18-class package view + dependency and transaction explanation',
                 '4.5':'manifest-driven five-module source + listings + verified signatures/behavior templates'},
     'structural_status':'passed','visual_review':'separate required human-readable evidence; not implied by this script'}
(root/'research/v3-artifact-audit.json').write_text(json.dumps(out,indent=2))
print(json.dumps({k:v for k,v in out.items() if k not in ('embedded_unchanged_images','generated_code')},indent=2))
