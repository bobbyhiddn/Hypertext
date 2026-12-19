from pack import *
from reportlab.pdfgen.canvas import Canvas
from reportlab import rl_config
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
from subprocess import check_output
import tempfile,re
rl_config.useA85=0
file=KIT/'Print-at-home'/'Check-one-sheet.pdf'
test=['w003','w004','w020','w023','w021','w090','l002','l027']
def make():
 c=Canvas(str(file),pagesize=(792,612),pageCompression=0,invariant=1)
 c.setTitle('Hypertext   /   Parallel 01   /   Size check')
 c.setAuthor('Hypertext')
 c.setViewerPreference('PrintScaling','None')
 navy='#162D44';gold='#91612C';teal='#165D53'
 def label(x,y,text,font,size,color,space):
  assert stringWidth(text,font,size)<=space,text
  c.setFont(font,size);c.setFillColor(HexColor(color));c.drawString(x,y,text)
 def rule(x,y,x2,y2,color,width):
  c.setLineWidth(width);c.setStrokeColor(HexColor(color));c.line(x,y,x2,y2)
 label(36,578,'H Y P E R T E X T','Helvetica-Bold',11,teal,117)
 label(163,577,'Parallel  01','Times-Bold',16,navy,112)
 label(276,578,'Read the ability, the smallest references and the three facts in table light.','Helvetica',10,navy,358)
 label(668,578,'SIZE CHECK','Helvetica-Bold',10,gold,88)
 label(36,27,'US Letter landscape    /    Actual size (100%)    /    No fitting    /    Measure the outer ticks before cutting','Helvetica',10,navy,483)
 label(541,27,'2 inches','Helvetica-Bold',10,teal,61)
 for x in [612,684,756]:rule(x,25,x,35,teal,1)
 rule(612,30,756,30,teal,1)
 for x in range(36,757,180):
  for y in [44,560]:rule(x,y,x,y+8,gold,.5)
 for y in (54,306,558):
  for x in (26,758):rule(x,y,x+8,y,gold,.5)
 for i,k in enumerate(test):
  c.drawImage(ImageReader(rgb(HOME/'trim'/(k+'.png'))),36+(i%4)*180,306-(i//4)*252,180,252)
 c.showPage();c.save()
def check():
 raw=file.read_bytes()
 assert b'/PrintScaling /None' in raw and b'612 30 m 756 30 l' in raw
 assert len(re.findall(rb'180 0 0 252 (\d+) (\d+) cm',raw))==8
 assert '792 x 612 pts' in check_output(['pdfinfo',file]).decode()
 with tempfile.TemporaryDirectory(dir=D)as td:
  path=Path(td)
  check_output(['pdfimages',file,path/'tile'])
  for k,f in zip(test,sorted(path.glob('tile-*.ppm')),strict=True):
   assert rgb(f).tobytes()==rgb(KIT/path_for(k)).crop((37,37,787,1087)).tobytes()
  check_output(['pdftoppm','-r','300','-x','2530','-y','2390','-W','640','-H','70','-singlefile',file,path/'scale'])
  m=rgb(path/'scale.ppm').getchannel('R')
  for i in (20,320,620):assert m.crop((i-2,18,i+3,25)).getextrema()[0]<70
  assert all(m.crop((i,31,i+1,39)).getextrema()[0]<70 for i in range(21,620))
 print('Test sheet, 8 exact RGB crops, 2 inches at 300 ppi',file.stat().st_size)
path_for=path
if __name__=='__main__':make();check()
