"""Contact sheets drawn exclusively from matched Game Crafter downloads."""
from staging_report import *
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
import io, textwrap
navy='#142b45'
muted='#45566a'
gold='#966923'
line='#d8ceb9'
teal='#07605a'
pale='#ece9da'
paper='#fffdf8'
sans='Helvetica'
bold='Helvetica-Bold'
serif='Times-Bold'
class PrintReview:
 def __init__(self,D,out):
  self.D=D
  self.shown=[]
  self.c=canvas.Canvas(str(out),pagesize=(612,792),pageCompression=1)
  self.c.setTitle('Hypertext | Towerfall  -  Saved print artwork')
  self.c.setAuthor('Hypertext')
  self.page=0
 def txt(self,x,y,s,size=10,font=sans,ink=navy,align='left',maxw=540):
  c=self.c
  s=str(s)
  w=c.stringWidth(s,font,size)
  left=x-({'left':0,'right':w,'center':w/2}[align])
  need(w<=maxw+0.1 and left>=15 and left+w<=597 and 0<y<792,'text outside layout '+s)
  c.setFont(font,size)
  c.setFillColor(HexColor(ink))
  c.drawString(left,y,s)
  return w
 def rule(self,y,x=34,end=578):
  self.c.setStrokeColor(HexColor(line))
  self.c.setLineWidth(.6)
  self.c.line(x,y,end,y)
 def link(self,x,y,title,u,size=10,maxw=540):
  need(u==GAME or u.startswith(GAME+'/') or u.startswith('https://help.thegamecrafter.com/article/'),'link')
  w=self.txt(x,y,title,size,bold,teal,maxw=maxw)
  self.c.linkURL(u,(x-1,y-3,x+w+1,y+size+2),relative=0,thickness=0)
  self.c.setLineWidth(.4)
  self.c.setStrokeColor(HexColor(teal))
  self.c.line(x,y-1.5,x+w,y-1.5)
 def start(self,title,subtitle,tag,target=GAME):
  self.page+=1
  c=self.c
  c.setFillColor(HexColor(paper))
  c.rect(0,0,612,792,fill=1,stroke=0)
  c.bookmarkPage('p%d'%self.page)
  c.addOutlineEntry(title,'p%d'%self.page)
  self.txt(34,751,'H Y P E R T E X T     /     T O W E R F A L L',10,bold,gold)
  self.txt(578,751,tag,9,bold,muted,'right')
  self.rule(739)
  self.txt(34,703,title,29,serif)
  self.txt(35,682,subtitle,10,sans,muted)
  self.rule(51)
  self.link(34,29,'Open private game' if target==GAME else 'Open this component',target)
  self.txt(310,29,'Saved images   /   Review full proofs in the editor',9,sans,muted,'center')
  self.txt(578,29,'19 DEC 2026    /    %02d'%self.page,9,bold,gold,'right')
 def pic(self,k,x,y,w,h):
  r=self.D[k]
  path=Path(r['evidence'])
  need(r['status'] in OK and validate_evidence(self.D,k) in saved.MATCHES,'saved preview '+k)
  with Image.open(path) as im:
   ratio=min(w/im.width,h/im.height)
   sw,sh=im.width*ratio,im.height*ratio
   im.thumbnail((int(sw*3.3),int(sh*3.3)),Image.Resampling.LANCZOS)
   buf=io.BytesIO()
   im.convert('RGB').save(buf,'JPEG',quality=85,optimize=True,subsampling=1)
   buf.seek(0)
   self.c.drawImage(ImageReader(buf),x+(w-sw)/2,y+(h-sh)/2,sw,sh)
  self.shown.append(k)
 def end(self):
  self.c.showPage()
 def finish(self):
  need(ledger.Counter(self.shown)==ledger.Counter(list(self.D)) and self.page==9,'expected one example per field')
  self.c.save()

