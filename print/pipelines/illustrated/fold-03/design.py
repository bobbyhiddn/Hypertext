"""Babel Alpha • folded guide, matched reading proof 03. Coordinates from top left, in points."""
from pathlib import Path
from hashlib import sha256
import json, re, math, os
from functools import lru_cache
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
import edition
D=edition.output()
K=edition.BASE/'christmas-2026'
S=Path('/home/cap/Code/Hypertext/.worktrees/christmas-2026')
G=Path('/home/cap/Code/Hypertext-Game')
P=D/edition.TITLE
for f,n in zip('RBIA',['Serif-Regular','Serif-Bold','Serif-Italic','Sans-Regular']):
 fm.registerFont(TTFont(f,str(G/'assets/fonts'/('Liberation'+n+'.ttf'))))
navy='#182A45';green='#14584E';ink='#182536';ivory='#FCF8EF';gold='#845217'
gilt='#F1CD8D';sand='#BD9859'; white='#FFFFFF'; tea='#F3E9D5'
deck=json.loads((K/'checks/deck.json').read_text())
errors=[]; layout={}; over=[]; seen={}
c=canvas.Canvas(str(D/'candidate.pdf'),pagesize=(792,612),invariant=1,pageCompression=1)
c.setTitle('Hypertext   /   Folding guide   /   Babel Alpha   /   Reading proof 03')
c.setAuthor('Hypertext')
c.setSubject('Reading proof 03   /   D15 E15 F15 D20 E20 F20   /   Two sheets')
def rect(x,t,w,h,k):
 c.setFillColor(HexColor(k));c.rect(x,-t-h,w,h,stroke=0,fill=1)
def rule(x,y,X,Y,k=sand,w=.55):
 c.setStrokeColor(HexColor(k)); c.setLineWidth(w); c.line(x,-y,X,-Y)
def gem(x,y,r=2,k=gold):
 c.saveState();c.translate(x,-y);c.rotate(45);rect(-r,-r,r*2,r*2,k);c.restoreState()
def frame(x,y,w,h,color=sand,z=.6):
 c.setStrokeColor(HexColor(color));c.setLineWidth(z);c.rect(x,-y-h,w,h,fill=0,stroke=1)
width=fm.stringWidth
def put(x,y,s,f='R',z=11.5,k=ink,m='l',limit=149):
 w=width(s,f,z)
 if w>limit+.03: errors.append(('wide',s,round(w,2),limit))
 x-=w/2 if m=='c' else w if m=='r' else 0
 if key:
  lines.append(dict(text=s,x=x,y=y,width=w,face=f,size=z))
 c.setFillColor(HexColor(k));c.setFont(f,z);c.drawString(x,-y,s)
@lru_cache(None)
def source(i):
 r=next(r for r in deck if r['deck']==('cards' if i>0 else 'lots') and r['id']==abs(i))
 p=S/r['print'];assert sha256(p.read_bytes()).hexdigest()==r['print_sha256']
 im=Image.open(p);assert im.size==(825,1125)
 seen[i]=r['print_sha256']
 native=S/r['source']
 assert sha256(native.read_bytes()).hexdigest()==r['source_sha256']
 native=Image.open(native).convert('RGB');assert native.size==(1024,1536)
 return native
def art(i,x,t,w,h,coords=None):
 # Illustration window. Exact source aspect throughout, clipping only the scenery.
 l,u,r,b=coords or (84,181,665,341)
 # Undo the 689 x 1034 fit in the family trim, taking originals at native resolution.
 l,r=[round((v-31)*1024/689) for v in (l,r)]
 u,b=[round((v-8)*1536/1034) for v in (u,b)]
 iw,ih=r-l,b-u
 sc=max(w/iw,h/ih)
 cx,cy=x+(w-iw*sc)/2,t+(h-ih*sc)/2
 im=edition.common(i,(l,u,r,b),source(i))
 images.append(dict(card=i,box=[x,t,w,h],crop=[l,u,r,b],sha256=sha256(im.tobytes()).hexdigest()))
 c.saveState(); clip=c.beginPath();clip.rect(x,-t-h,w,h)
 c.clipPath(clip,stroke=0,fill=0)
 c.drawImage(ImageReader(im),cx,-cy-ih*sc,iw*sc,ih*sc)
 c.restoreState()
def cover(i,title,caption):
 rect(4,4,163,235,tint)
 frame(8,8,155,227,gilt,.68);frame(10.5,10.5,150,222,sand,.3)
 for x in [10.5,160.5]:
  for y in [10.5,232.5]:gem(x,y,1.8,gilt)
 put(85.5,27,'B A B E L    /    A L P H A','A',8.6,gilt,'c')
 put(85.5,56,'Hypertext','B',28,ivory,'c')
 # Arch, two gold archivolts. Window centers on the existing painting.
 def arch(x,t,w,h):
  r=w/2;p=c.beginPath();p.moveTo(x,-t-h);p.lineTo(x,-t-r)
  p.curveTo(x,-t-.4477*r,x+.4477*r,-t,x+r,-t)
  p.curveTo(x+1.5523*r,-t,x+w,-t-.4477*r,x+w,-t-r)
  p.lineTo(x+w,-t-h);p.close();return p
 c.saveState();c.clipPath(arch(27.5,66,116,91),fill=0,stroke=0)
 art(i,27.5,66,116,91,(210,177,540,348))
 c.restoreState()
 for off in [0,3]:
  c.setStrokeColor(HexColor(gilt));c.setLineWidth(.72 if not off else .42)
  c.drawPath(arch(27.5-off,66-off,116+2*off,91+2*off),fill=0,stroke=1)
 for x in [25,146]:gem(x,124,1.8,gilt)
 rect(18,153,135,1.2,gilt)
 put(85.5,181,title,'B',16.3,ivory,'c',141)
 put(85.5,198,caption,'I',11.5,ivory,'c',141)
 rule(31,207,74,207,gilt);rule(97,207,140,207,gilt);gem(85.5,207,1.8,gilt)
 put(85.5,222,key.replace('-','   /   ')+'     •     OPEN FLAT','A',8.5,gilt,'c',140)
def table(y):
 # Public zone map, separate face-down and face-up areas.
 for n,label in enumerate(('Tower','Sheol','Resolve')):
  x=11+51*n
  rect(x,y,47,31,tint if n==0 else tea if n==1 else ivory)
  frame(x,y,47,31,tint,.7)
  k=ivory if n==0 else tint
  put(x+23.5,y+12,label,'B',11,k,'c',45)
  put(x+23.5,y+24,('down','up','aside')[n],'I',10.5,k,'c',43)
 rect(11,y+35,149,18,tea)
 put(85.5,y+48,'Shared Chapter Lot','B',11,tint,'c')
 return y+59
def match(y):
 for j,(name,word,xc) in enumerate(zip(['NOUN','VERB','ADJECTIVE','NAME','TITLE'],['EARTH','BUILD','MIGHTY','SETH','KEEPER'],[155,264,380,494,601])):
  t=y+21*j
  if j%2==0:rect(11,t,149,20,tea)
  art(-2,14,t+1.2,17.5,17.6,(xc-22,516,xc+22,561))
  put(37,t+13.7,name,'R',11,ink,limit=65)
  put(157,t+13.7,word,'B',11.5,tint,'r',58)
 return y+110
key=None

