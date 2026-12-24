"""Six actual trims at one scale. Surrounds and captions never enter card pixels."""
from press import *
from register03 import tracks
from PIL import ImageFont
def board():
 from reportlab.lib.utils import open_for_read
 # Typeset guide matter off the cards. Use embedded base PDF fonts for this surround.
 keys=['w003','w020','w023','w004','w015','w065']
 path=D/'run01';source=read(path/'index.json')
 W0,H0=2448,2412
 target=D/'Hypertext-03-Comparison.png'
 x0=60;y0=173;dy=1126;dx=789
 with tempfile.TemporaryDirectory(dir=D)as tmp:
  folder=Path(tmp);p=folder/'labels.pdf'
  canvas=Canvas(str(p),pagesize=(W0,H0),invariant=1)
  def color(cl):canvas.setFillColor(HexColor(cl))
  def tag(x,y,text,font,size,fill):
   color(fill);canvas.setFont(font,size)
   canvas.drawString(x,H0-y,text)
  gold='#E9BF79';ivory='#FFF5DD';dim='#CFDDD9'
  color('#132b33');canvas.rect(0,0,W0,H0,fill=1,stroke=0)
  tag(x0,67,'HYPERTEXT', 'Times-Bold',56,ivory)
  tag(x0+366,62,'CHRISTMAS 2026    /    PRIVATE PROOF 03','Helvetica-Bold',27,gold)
  title='One layout across 90 Words'
  tag(W0-x0-stringWidth(title,'Times-Roman',44),65,title,'Times-Roman',44,ivory)
  color('#99754C');canvas.rect(x0,H0-100,W0-2*x0,3,fill=1,stroke=0)
  for j,k in enumerate(keys):
   x=x0+j%3*dx;y=y0+j//3*dy
   tag(x,y-20,source[k]['label'],'Helvetica-Bold',33,ivory)
   ref='SHEET %02d'%(1+W.index(k)//8)
   tag(x+750-stringWidth(ref,'Helvetica-Bold',23),y-20,ref,'Helvetica-Bold',23,gold)
  tag(x0,H0-32,'Ability on the left    /    Old and New Testament above paired language notes    /    Three facts below','Helvetica',29,dim)
  tail='SAME SCALE    /    PRINT REVIEW OPEN'
  tag(W0-x0-stringWidth(tail,'Helvetica-Bold',23),H0-34,tail,'Helvetica-Bold',23,gold)
  canvas.showPage();canvas.save()
  subprocess.run(['pdftoppm','-r','72','-singlefile',p,folder/'captions'],check=True)
  board=rgb(folder/'captions.ppm');ok(board.size==(W0,H0))
 pen=ImageDraw.Draw(board)
 join=c.trimbox(tracks()[5]);cy=(join[1]+join[3])//2
 for j,k in enumerate(keys):
  x=x0+j%3*dx;y=y0+j//3*dy
  pen.rectangle((x-2,y-2,x+751,y+1051),outline='#E8C687',width=2)
  board.paste(rgb(path/'trim'/(k+'.png')),(x,y))
  for sx in (x-19,x+754):pen.rectangle((sx,y+cy-2,sx+15,y+cy+1),fill='#efba62')
 board.save(target,dpi=(300,300),compress_level=6)
 verify=rgb(target)
 for j,k in enumerate(keys):
  x=x0+j%3*dx;y=y0+j//3*dy
  card=verify.crop((x,y,x+750,y+1050))
  ok(c.pixels(card)==source[k]['pixels'] and identical(card,rgb(path/'trim'/(k+'.png'))))
 print(target.name,verify.size,target.stat().st_size,sha(target)[:16])
 write(D/'comparison.json',dict(cards=keys,surround=[W0,H0],offset=[x0,y0],step=[dx,dy],sha256=sha(target),pixels=[source[k]['pixels'] for k in keys]))
if __name__=='__main__':board()
