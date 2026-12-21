"""Regenerate the separately checked print edition. Run from the repository root."""
import re,hashlib
from pathlib import Path
from html import escape
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.lib.colors import HexColor
for face,fn in [('Disp','Lora_400Regular'),('Normal','DMSans_400Regular'),('Strong','DMSans_700Bold'),('Mono','DMMono_400Regular')]:
 fm.registerFont(TTFont(face,'assets/fonts/'+fn+'.ttf'))
fm.registerFont(TTFont('Signature','scripts/print-font/CormorantGaramond_700Bold.ttf'))
fm.registerFontFamily('Normal',normal='Normal',bold='Strong')
w,h=A4
blue='#123CAC'
src=Path('content/ARL-1.0.txt').read_text()
raw=re.split(r'(?m)^(\d+\. .+|END OF TERMS AND CONDITIONS|APPENDIX:.+)$',src)
parts=list(zip(raw[1::2],raw[2::2]))
doc=canvas.Canvas('content/ARL-1.0.pdf',pagesize=A4,invariant=True)
doc.setTitle('AlephN Reciprocal License | Version 1.0')
doc.setAuthor('AlephN')
doc.setSubject('ARL-1.0 / English text')
def label(x,y,s,font='Mono',size=9,c=blue):
 doc.setFont(font,size);doc.setFillColor(HexColor(c));doc.drawString(x,y,s)
def rule(y):
 doc.setStrokeColor(HexColor('#c8d0e4'));doc.setLineWidth(.5);doc.line(45,y,w-45,y)
# Keep each section intact, including all seven Section 5 criteria.
for n,indices in enumerate([[0,1],[2,3],[4,5],[6,7,8],[9,10,11,12]],1):
 doc.drawImage('assets/alephn.png',41.9,h-54.45,31.2,31.2,mask='auto')
 label(76.3,h-46.3,'AlephN','Signature',30.6,'#191919')
 label(w-179,h-43,'ARL-1.0   /   ENGLISH')
 rule(h-64);rule(44)
 label(45,26,'alephn.org/licenses/arl-1.0')
 label(w-85,26,('%02d / 05'%n))
 def layout(sz,draw=False):
  y=h-82;cw=w-90
  if n==1:
   if draw:label(45,y-29,'AlephN Reciprocal License','Disp',29,'#0B1430');label(46,y-52,'Version 1.0     https://alephn.org','Mono',10)
   y-=68
  for idx in indices:
   heading,body=parts[idx];y-=7
   if draw:
    doc.bookmarkPage('s%d'%idx);doc.addOutlineEntry(heading,'s%d'%idx)
    label(45,y-13,heading,'Strong' if idx!=11 else 'Mono',14.2 if idx!=11 else 9.5)
   y-=22
   for line in body.strip().splitlines():
    if not line: continue
    txt=escape(line)
    if idx==4: txt=re.sub('^([(][a-g][)] )([A-Z][a-z]+(?: restriction)?)',r'<b>\1\2</b>',txt)
    mono=idx==12 and not line.startswith('This Appendix')
    sty=ParagraphStyle('p',fontName='Mono' if mono else 'Normal',fontSize=sz*(.9 if mono else 1),leading=sz*1.33,textColor=HexColor('#141E30'),splitLongWords=0)
    p=Paragraph(txt,sty);pw,ph=p.wrap(cw,h);y-=ph
    if draw:p.drawOn(doc,45,y)
    y-=4.5
   y-=4
  return y
 size=11.05
 while layout(size)<52:size-=.05
 print(n,round(size,2),round(layout(size,True),2))
 doc.showPage()
doc.save()
Path('content/print.sha256').write_text(hashlib.sha256(src.encode()).hexdigest()+'\n')
