from pathlib import Path
import sys
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent/'print-prep-03'))
"""Produce one reversible Letter proof at exact trim. Original RGB only."""
from edition import *
from reportlab import rl_config
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
rl_config.useA85=0
rl_config.invariant=1
PROOF='Hypertext-Parallel-Home.pdf'
GUIDE='Hypertext-Folding-Guide-03.pdf'
def booklet(source,dest):
 dest.mkdir()
 deck=read(source/'index.json')
 proof=dest/PROOF
 doc=Canvas(str(proof),pagesize=(792,612),invariant=1,pageCompression=0,pdfVersion=(1,7))
 doc.setTitle('Hypertext  /  Christmas 2026  /  Parallel 01')
 doc.setAuthor('Hypertext')
 doc.setSubject('Private reading proof 01. Play lettering +20%. Learning text at original size.')
 doc.setViewerPreference('PrintScaling','None')
 doc.setViewerPreference('Duplex','DuplexFlipShortEdge')
 navy='#182D46';gold='#895423';teal='#116055'
 def tag(x,y,s,font,size,color,maxw,r=False):
  width=stringWidth(s,font,size)
  ok(width<=maxw,s,width)
  doc.setFillColor(HexColor(color));doc.setFont(font,size)
  doc.drawString(x-width if r else x,y,s)
 def line(a,b,x,y,color,width):
  doc.setLineWidth(width);doc.setStrokeColor(HexColor(color));doc.line(a,b,x,y)
 pages=[];allcards=W+L
 for sheet in range(15):
  batch=allcards[sheet*8:sheet*8+8]
  names=[deck[k]['label'].title() for k in batch]
  for rev in [False,True]:
   keys=batch if not rev else batch[3::-1]+batch[7:3:-1]
   mark='BACKS' if rev else 'FACES'
   if not rev:
    name=f'sheet{sheet+1}';doc.bookmarkPage(name)
    doc.addOutlineEntry(f'{sheet+1:02}   {names[0]} / {names[-1]}',name)
   tag(36,578,'H Y P E R T E X T','Helvetica-Bold',11,teal,116)
   tag(158,577,'Parallel   /   01','Times-Bold',15,navy,173)
   tag(336,578,f'{names[0]}  /  {names[-1]}','Helvetica',11,navy,236)
   tag(756,578,f'{sheet+1:02} of 15     /     {mark}','Helvetica-Bold',11,teal,164,True)
   tag(36,27,'US Letter landscape     /     Actual size (100%)     /     Flip on short edge     /     Cut on front ticks','Helvetica',10,navy,480)
   tag(550,27,'2 inches','Helvetica-Bold',10,teal,58)
   line(612,30,756,30,teal,1)
   for x in [612,684,756]:line(x,25,x,35,teal,1)
   for x in range(36,757,180):
    line(x,44,x,52,gold,.5);line(x,560,x,568,gold,.5)
   for y in (54,306,558):
    line(26,y,34,y,gold,.5);line(758,y,766,y,gold,.5)
   entries=[]
   for n,key in enumerate(keys):
    face=key[0]+'000' if rev else key
    tile=source/'trim'/(face+'.png');box=deck[face]
    ok(sha(tile)==box['image'])
    image=rgb(tile)
    ok(image.size==(750,1050) and c.pixels(image)==box['pixels'])
    x=36+180*(n%4);y=306-252*(n//4)
    doc.drawImage(ImageReader(image),x,y,180,252)
    entries.append(dict(card=key,tile=face,x=x,y=y,pixels=box['pixels']))
   pages.append(entries);doc.showPage()
 doc.save()
 write(dest/'sheets.json',dict(pages=pages,pdf=sha(proof),index=sha(source/'index.json'),physical=None))
 print(dest.name,proof.stat().st_size,sha(proof)[:16])
