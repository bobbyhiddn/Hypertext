"""Actual size US Legal folding sheets, panels in reading order and guide-source checks."""
from tower import *
from reportlab import rl_config
rl_config.useA85=0
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from io import BytesIO
for fid,fn in [('Label','LiberationSans-Regular.ttf'),('Head','LiberationSerif-Bold.ttf'),('Italic','LiberationSerif-Italic.ttf')]:
 fm.registerFont(TTFont(fid,str(F/fn)))
def pdf(name,title,size):
 c=canvas.Canvas(str(D/name),pagesize=size,pageCompression=1,invariant=1)
 c.setTitle(title);c.setAuthor('Hypertext');c.setSubject('Private family proof')
 c.setViewerPreference('PrintScaling','None')
 return c
def place(c,im,box,quality=95):
 data=BytesIO();im.convert('RGB').save(data,'JPEG',quality=quality,subsampling=0,optimize=True)
 data.seek(0);c.drawImage(ImageReader(data),*box)
navy='#132445';teal='#11433b';gold='#745321'
def line(c,x,y,u,v,col=navy,w=.65):
 c.setStrokeColor(HexColor(col));c.setLineWidth(w);c.line(x,y,u,v)
def label(c,x,y,t,z=10,f='Label',align='l',color=navy):
 width=fm.stringWidth(t,f,z);l=x-{'l':0,'r':width,'c':width/2}[align]
 assert 10<=l and l+width<=c._pagesize[0]-10 and y>=10 and y+z*.78<c._pagesize[1]-9,(t,l,width,y)
 c.setFillColor(HexColor(color));c.setFont(f,z);c.drawString(l,y,t)
 return l,l+width
def marks(c):
 for y,s in [(135,-1),(477,1)]:
  for col,w in [('#ffffff',2.2),(navy,.6)]:
   for x,dx in [(108,-1),(900,1)]:
    line(c,x,y+s,x,y+19*s,col,w);line(c,x+dx,y,x+19*dx,y,col,w)
   for x in (306,504,702):
    line(c,x,y+s,x,y+20*s,col,w)
  for x in (306,504,702):
   p=c.beginPath();p.moveTo(x,y+s)
   p.lineTo(x-3,y+s*8);p.lineTo(x+3,y+s*8);p.close()
   c.setStrokeColor(HexColor('#ffffff'));c.setLineWidth(.45);c.setFillColor(HexColor(teal));c.drawPath(p,stroke=1,fill=1)
   label(c,x,y+23*s-(7 if s==-1 else 0),'FOLD',8,'Label','c',teal)
def ruler(c,x,y):
 line(c,x,y,x+144,y)
 for j in range(17):
  t=6 if j%8==0 else 4 if j%4==0 else 2
  line(c,x+j*9,y-t,x+j*9,y+t)
 label(c,x+72,y-19,'2 INCHES',9,'Label','c',gold)
def upright(name,back):
 p=D/'Upload'/name
 raw=I.open(p)
 assert raw.size==(3375,1500) and raw.mode=='RGB'
 assert all(abs(v-300)<.1 for v in raw.info['dpi'])
 im=raw.transpose(T.ROTATE_180) if back else raw.copy()
 assert not ImageChops.difference(im,I.open(C/name)).getbbox()
 return im
fold='Proofs/Hypertext-Fold-Test.pdf';read='Proofs/Hypertext-Reader.pdf'
def create():
 sheet=pdf(fold,'Hypertext  |  Two Tarot Folios  ·  Legal, landscape, short edge',(1008,612))
 reader=pdf(read,'Hypertext  |  First Chapter and At the Table',(198,342))
 for i,n,title in [(1,'Learn','First Chapter'),(2,'Table','At the Table')]:
  tint=navy if i==1 else teal
  for j,side in enumerate(['Face','Back']):
   name=f'{i}-{n}-{side}.png';im=upright(name,j)
   key=f'{n}-{side}'
   sheet.bookmarkPage(key)
   sheet.addOutlineEntry(title+'  /  '+side,key)
   place(sheet,im,(99,126,810,360),96)
   marks(sheet)
   label(sheet,108,563,'HYPERTEXT     /     TAROT FOLIO     %02d'%i,11,'Label','l',gold)
   label(sheet,108,531,title+'   /   '+('Back, panels 05–08' if j else 'Face, panels 01–04'),22,'Head','l',tint)
   label(sheet,900,561,'US Legal    •    14 × 8½ inches    •    Landscape',12,'Label','r',tint)
   label(sheet,900,535,'Print at 100% on both sides. Flip on the short edge.',12,'Label','r',tint)
   label(sheet,108,76,'Check the scale and registration' if j else 'Fold to 2¾ × 4¾ inches',15,'Head','l',tint)
   if j:
    msg=['Check the ruler. Hold this side up to the light to compare cut marks. Trim from the Face only.',
     'Turn the strip left to right like a book. Both sides should read upright. The upload Back is already rotated.']
   else:
    msg=['Before trimming, crease between each pair of arrows. Cut at the four corners. Lay the strip Face up.',
         'Fold both ends underneath. Bring panels 02 and 03 together. The cover and panel 04 should face out.']
   for k,t in enumerate(msg):assert label(sheet,108,55-16*k,t,11)[1]<740
   ruler(sheet,756,64);sheet.showPage()
   for a in range(4):
    pn=a+1+j*4;key=f'{n}-{pn:02}'
    reader.bookmarkPage(key)
    if pn==1:reader.addOutlineEntry(title,key)
    x=38+a*825
    place(reader,im.crop((x,38,x+825,1463)),(0,0,198,342),94)
    reader.showPage()
 sheet.save();reader.save()
if __name__=='__main__':create()
