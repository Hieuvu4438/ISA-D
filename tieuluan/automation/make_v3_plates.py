"""Lay out unchanged native diagram exports on readable A3 diagram sheets."""
from pathlib import Path
import re
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib.units import mm

root=Path(__file__).resolve().parents[1]
report=root/'report-v3'
text=(report/'design.tex').read_text(encoding='utf-8')
output=report/'plates';output.mkdir(exist_ok=True)
for key,caption,label in re.findall(r'\\platediagram\{([^}]+)\}\{([^}]+)\}\{([^}]+)\}',text):
    path=root/'diagrams'/(key+'.png')
    with Image.open(path) as im:iw,ih=im.size
    page=landscape(A3) if iw/ih>1.4 else A3
    width,height=page
    pdf=canvas.Canvas(str(output/(key+'.pdf')),pagesize=page)
    pdf.setTitle(caption);pdf.setAuthor('Vu Dinh Hieu - B23DCCE036')
    pdf.setFont('Helvetica-Bold',12)
    # Captions are wrapped to avoid text outside the sheet.
    from reportlab.lib.utils import simpleSplit
    y=height-45*mm
    for line in simpleSplit(caption,'Helvetica-Bold',12,width-40*mm):
        pdf.drawString(20*mm,y,line);y-=16
    scale=min((width-40*mm)/iw,(y-40*mm)/ih)
    dw,dh=iw*scale,ih*scale
    pdf.drawImage(str(path),(width-dw)/2,y-10*mm-dh,dw,dh)
    pdf.setFont('Helvetica',9)
    pdf.drawString(20*mm,15*mm,'Atelier Fashion | V3 | Native Visual Paradigm diagram | A3 diagram sheet')
    pdf.showPage();pdf.save()
    print(key, 'A3 landscape' if width>height else 'A3 portrait')
