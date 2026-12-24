"""Two US Letter leaves. Every printed card and detail is a single unchanged image.
Guides never touch an image. Ribbon and label diagrams encode lengths, never game art."""
from common import get

from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor as color
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from pathlib import Path
import json, hashlib
from PIL import Image
base=Path(__file__).resolve().parent
fonts=Path('/home/cap/Code/Hypertext-Game/assets/fonts')
for tag,name in [('R','Serif-Regular'), ('B','Serif-Bold'), ('I','Serif-Italic'), ('S','Sans-Regular')]:
 fm.registerFont(TTFont(tag,str(fonts/('Liberation'+name+'.ttf'))))
navy='#162940';ink='#233549';gold='#865021';green='#116154';paper='#FBF7EE';rule='#DACBB2'
wheat='#F1E5CC';sea='#E2EFE8';clay='#9A3F26'
pdf=base/'Hypertext-Reading-Scale.pdf'
p=canvas.Canvas(str(pdf),pagesize=(612,792),invariant=1,initialFontName='R')
p.setTitle('Hypertext  /  Lettering at reading size')
p.setAuthor('Hypertext   •   Print studies')
index={'labels':[],'images':[]}
def text(x,top,s,size=12,f='R',c=ink,align='left',limit=532):
 w=fm.stringWidth(s,f,size)
 x=x-{'left':0,'middle':w/2,'right':w}[align]
 assert w<=limit and x>=29 and x+w<=583,(s,w,x)
 p.setFillColor(color(c));p.setFont(f,size);p.drawString(x,792-top,s)
 index['labels'].append([p.getPageNumber(),s])
def box(x,y,w,h,c):
 p.setFillColor(color(c));p.rect(x,792-y-h,w,h,fill=1,stroke=0)
def line(x,y,X,Y,c=rule,s=.75):
 p.setStrokeColor(color(c));p.setLineWidth(s);p.line(x,792-y,X,792-Y)
def plate(k,x,t,rect=None,scale=1):
 im=get(k)
 assert im.size==(750,1050)
 if rect:im=im.crop(rect)
 w,h=im.width*.24*scale,im.height*.24*scale
 p.drawImage(ImageReader(im),x-w/2,792-t-h,w,h)
 index['images'].append([p.getPageNumber(),k,rect,x-w/2,t,w,h,im.width,im.height,
                         hashlib.sha256(im.convert('RGB').tobytes()).hexdigest(),scale])
def head(n,slug,title,sub):
 box(0,0,612,792,paper)
 box(0,0,612,8,navy);box(0,8,612,2,'#B78146')
 text(38,39,'H Y P E R T E X T',11,'B',navy)
 text(574,39,'READING SIZE     /     PROOF      •      0'+str(n)+'   OF   02',9,'S',gold,'right')
 line(38,50,574,50)
 text(38,72,slug,9,'S',green)
 text(37,106,title,31,'B',navy)
 text(38,129,sub,13,'I')
def foot(n):
 line(38,720,574,720)
 line(40,744,184,744,navy,1.75)
 for x in (40,112,184):line(x,739,x,749,navy,1.5)
 text(112,764,'2 inches',10,'S',navy,'middle')
 text(574,744,'US Letter   /   Print at 100%   /   Measure the bar first',10.5,'S',navy,'right')
 text(574,763,'Christmas originals and spacing measurements only',11,'I',green,'right')
 p.showPage()
words=json.loads((base/'words.json').read_text())
def scale_band(k,center,top,f,lot=False):
 if lot:
  plate(k,center,top,(124,211,631,325),f)
  plate(k,center,top+35,(110,509,648,657),f)
 else:
  plate(k,center,top,(79,448,679,527),f)
def caption(x,t,label):
 text(x,t,label,9,'S',gold,'middle',173)

head(1,'ORIGINAL LETTERING     /     01','Three cards at reading size',
     'Compare the two abilities and the Lot rewards. The original cards above the strips are actual size.')
for k,x,label,mm in [('w003',120,'MIGHTY','0.85 mm'),('w004',306,'SCATTER','0.85 mm'),
                      ('l027',492,'CREATION','2.29 mm')]:
 plate(k,x,143)
 caption(x,413,label)
 scale_band(k,x,454,1.15,k=='l027')
 scale_band(k,x,560,1.2,k=='l027')
 if k!='l027':
  for y,val in [(495,'0.97 mm'),(601,'1.02 mm')]:
   text(x,y,'Lowercase height',10.5,'I',ink,'middle',166)
   text(x,y+19,mm+'  to  '+val,12,'B',navy,'middle',166)
for t,label in [(439,'15% LARGER'),(545,'20% LARGER')]:
 box(30,t-13,552,19,sea)
 text(41,t,label,9,'S',green)
 text(570,t,'Original strips   /   Line breaks unchanged',10,'I',green,'right')
line(30,650,582,650)
text(35,674,'What to look for',16,'B',navy)
text(35,692,'Can you tell who chooses the discard on Mighty? On Scatter, find the total needed on a Page.',11.8)
text(35,708,'On Creation, compare the two Letter values and the small ADJECTIVE label. The brace stays with the last pair.',11.3,limit=548)
foot(1)

head(2,'TWO TIGHT ABILITIES     /     02','Where a fourth line could fit',
     'Four lines could fit at 15%. The touching letters still need a full-card check.')
for k,x,label in [('w006',168,'CONFUSE'),('w023',444,'NAKED')]:
 plate(k,x,144)
 caption(x,411,label)
 for f,top in [(1.15,445),(1.20,502)]:
  text(x,top-8,str(round((f-1)*100))+'% LARGER',9,'S',green,'middle')
  scale_band(k,x,top,f)
 v=words[k]['15']
 assert v['spare']>0 and len(v['widths'])==4
 text(x,556,'Proposed line widths at 15%',12.5,'B',navy,'middle')
 for j,w in enumerate(v['widths']):
  y=566+9*j
  box(x-74,y,148,4.8,wheat)
  width_pt=148*w/878
  box(x-width_pt/2,y,width_pt,4.8,green)
 extra=v['spare']
 text(x,619,f"{extra} spare pixel"+('' if extra==1 else 's')+' in height',12,'B',navy,'middle')
 text(x,635,f"{v['need']} of {v['available']} blank rows used",11,'I',ink,'middle')
line(306,145,306,638)
box(36,649,540,62,sea)
text(48,668,'The strips show size. The green bars show the proposed line breaks.',13.1,'B',green)
text(48,685,'The bars use the width of each line in a four-line layout. One source pixel is about 0.06 mm.',11.5)
text(48,701,'All 16 Words with uncertain ink and the missing plus on Chorus still need a visual check.',11.5)
foot(2)
p.save()
(base/'study-index.json').write_text(json.dumps(index,indent=1)+'\n')
