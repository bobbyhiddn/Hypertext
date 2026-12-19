"""Both proofs are derived from the four actual upload images."""
from pathlib import Path
from PIL import Image,ImageChops
from reportlab import rl_config
rl_config.useA85=0
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from io import BytesIO
D=Path(__file__).resolve().parent
F=Path('/home/cap/Code/Hypertext-Game/assets/fonts')
for fid,fn in [('Label','LiberationSans-Regular.ttf'),('Head','LiberationSerif-Bold.ttf')]:
 fm.registerFont(TTFont(fid,str(F/fn)))
def pdf(name,title,size):
 c=canvas.Canvas(str(D/name),pagesize=size,pageCompression=1,invariant=1)
 c.setTitle(title);c.setAuthor('Hypertext  /  Babel Alpha');c.setSubject('Private family edition')
 c.setViewerPreference('PrintScaling','None')
 return c
def place(c,im,box,quality=96):
 # The print proof and the reader use high-quality unscaled 4:4:4 JPEGs.
 b=BytesIO();im.save(b,'JPEG',quality=quality,subsampling=0,optimize=True)
 b.seek(0);c.drawImage(ImageReader(b),*box)
navy=HexColor('#192842');teal=HexColor('#113f3c');gold=HexColor('#855016')
white=HexColor('#ffffff')
def label(x,y,t,z=9,f='Label',align='l',color=navy):
 w=fm.stringWidth(t,f,z);l=x-{'l':0,'r':w,'c':w/2}[align]
 assert 18<=l and l+w<=774 and y>=18 and y+z*.74<=595,(t,l,w,y)
 sheet.setFillColor(color);sheet.setFont(f,z);sheet.drawString(l,y,t)
 return l,l+w
def line(x,y,u,v,c=navy,w=.65):
 sheet.setStrokeColor(c);sheet.setLineWidth(w);sheet.line(x,y,u,v)
def marks(y):
 for col,w in [(white,1.8),(navy,.54)]:
  for v,sign in [(y,-1),(y+252,1)]:
   for x,sg in [(36,-1),(756,1)]:
    line(x,v+sign,x,v+sign*11,col,w)
    line(x+sg,v,x+sg*11,v,col,w)
 for v,sign in [(y,-1),(y+252,1)]:
  for x in (216,396,576):
   line(x,v+sign*1.5,x,v+sign*10,white,2.2)
   line(x,v+sign*1.5,x,v+sign*10,teal,.8)
   path=sheet.beginPath();path.moveTo(x,v+sign)
   path.lineTo(x-2.5,v+sign*5);path.lineTo(x+2.5,v+sign*5);path.close()
   sheet.setFillColor(teal);sheet.drawPath(path,stroke=0,fill=1)
def headers(back):
 l=label(43,587,'HYPERTEXT     /     BABEL ALPHA      •      '+('BACK     05 – 08' if back else 'FACE     01 – 04'),9,'Head')
 r=label(750,587,'US Letter   /   Landscape   /   Actual size (100%)   /   Duplex on the short edge',8.6,align='r')
 assert l[1]<r[0]-12
 msg=('Turn each strip left to right like a book. Both rows should be upright. Check alignment against the light.' if back else
      'Before trimming, crease at the three arrows on each strip. Cut at the corner marks on this side only.')
 assert label(46,303,msg,9.1,'Label')[1]<580
 line(602,305,746,305)
 for i in range(17):
  x=602+i*9;t=4 if i%8==0 else 2.6 if i%4==0 else 1.6
  line(x,305-t,x,305+t)
 sheet.setFillColor(white);sheet.rect(654,300,40,10,stroke=0,fill=1)
 label(674,302.5,'2 inches',8,'Label','c')
 label(396,18.5, ('Folded size    2½ × 3½ in     •     Learn on the blue strip. Keep the green score chart facing out.' if back else
     'Face up, fold the two end panels underneath. Bring panels 02 and 03 face to face. The cover and panel 04 stay outside.'),9,'Label','c',teal)
def upright(name,back):
 p=D/'Upload'/name
 raw=Image.open(p)
 assert raw.size==(3075,1125) and raw.mode=='RGB'
 assert all(abs(v-300)<.1 for v in raw.info['dpi'])
 im=raw.transpose(Image.Transpose.ROTATE_180) if back else raw.copy()
 assert not ImageChops.difference(im,Image.open(D/'checks'/name)).getbbox()
 return im
sheet=pdf('Hypertext-Fold-Test.pdf','Hypertext  |  Full-size fold test · Letter, short-edge duplex',(792,612))
reader=pdf('Hypertext-Read.pdf','Hypertext  |  First Chapter and At the table',(180,252))
for side in ['Face','Back']:
 back=side=='Back'
 for i,n,y in [(1,'Learn',324),(2,'Table',36)]:
  name=f'{i}-{n}-{side}.png'
  im=upright(name,back)
  place(sheet,im,(27,y-9,738,270))
  marks(y)
 headers(back);sheet.showPage()
sheet.save()
for i,n,heading in [(1,'Learn','First Chapter'),(2,'Table','At the table')]:
 for side in ['Face','Back']:
  im=upright(f'{i}-{n}-{side}.png',side=='Back')
  for j in range(4):
   p=j+1+(4 if side=='Back' else 0)
   key=f'{n}-{p:02}'
   if p==1: reader.bookmarkPage(key);reader.addOutlineEntry(heading,key)
   x=38+j*750;place(reader,im.crop((x,38,x+750,1088)),(0,0,180,252),94)
   reader.showPage()
reader.save()
