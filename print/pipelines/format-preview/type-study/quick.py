"""One-sheet, same-size PDF for the web. Preserve paths, embed the two 300 dpi masters as JPEG."""
from proof import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib import colors
from reportlab.lib.utils import ImageReader
from reportlab import rl_config
rl_config.useA85=0
def first():
 z=json.loads((dest/'checks/plan.json').read_text())
 fn='checks/Mighty-Scatter.pdf'
 c=Canvas(fn,pagesize=(612,792),pageCompression=1,invariant=1)
 c.setTitle('Hypertext | Mighty and Scatter | Actual size type study')
 c.setAuthor('Hypertext')
 def colour(s):c.setFillColor(colors.HexColor(s))
 def tx(x,y,s,pt=10,style='Helvetica',col=navy,align='left'):
  c.setFont(style,pt);colour(col)
  n=c.stringWidth(s,style,pt)
  x-=n*dict(left=0,center=.5,right=1)[align]
  assert x>=23 and x+n<=589,(s,n)
  c.drawString(x,792-y,s)
 def rule(x,y,x1,y1,w=.55):
  c.setStrokeColor(colors.HexColor(navy));c.setLineWidth(w);c.line(x,792-y,x1,792-y1)
 def draw(img,ops,x,y):
  c.saveState();c.translate(x,792-y);c.scale(.24,-.24)
  def paste(l,t,w,h,a,b):
   c.saveState();p=c.beginPath();p.rect(a,b,w,h);c.clipPath(p,stroke=0)
   c.translate(a-l,b-t+1050);c.scale(1,-1)
   c.drawImage(img,0,0,width=750,height=1050)
   c.restoreState()
  paste(0,0,750,1050,0,0)
  for op in ops:
   a,*v=op
   if a=='i':paste(*v)
   elif a=='r':
    colour(v[-1]);c.rect(*v[:-1],fill=1,stroke=0)
   else:
    assert a=='t'
    s,left,top,q,color=v
    c.saveState();c.translate(left,top);c.scale(q,q);colour(color)
    for ch in s:
     form='Letter'+str(ord(ch))
     if not c.hasForm(form):
      c.beginForm(form,-1000,-1500,2000,1000)
      ctx.new_path();ctx.move_to(0,0);ctx.text_path(ch)
      path=c.beginPath()
      for part,coords in ctx.copy_path():
       [path.moveTo,path.lineTo,path.curveTo,path.close][int(part)](*coords)
      c.drawPath(path,fill=1,stroke=0,fillMode=1)
      c.endForm()
     c.doForm(form)
     c.translate(advance(ch),0)
    c.restoreState()
  c.restoreState()
 tx(24,33,'HYPERTEXT     /     CHRISTMAS     +     TYPE STUDY',9,'Helvetica-Bold',copper)
 tx(588,33,'PAPER PROOF     /     WORDS',9,'Helvetica-Bold',navy,'right')
 tx(24,60,'Which size can you read at the table?',21,'Times-Bold')
 tx(24,77,'Print on US Letter at 100% or Actual size. Turn off Fit to page. Measure the line below before comparing.')
 rule(24,88,588,88)
 for j,k in enumerate(pages[0]):
  y=136+j*314
  tx(24,y-29,ref[k]['title'],15,'Times-Bold')
  tx(588,y-29,notes[k],9.5,'Helvetica',navy,'right')
  buf=io.BytesIO();trim(k).save(buf,format='JPEG',quality=88,subsampling=0,optimize=True)
  buf.seek(0);img=ImageReader(buf)
  for i,(p,title) in enumerate([('','CHRISTMAS'),('15','+15%'),('20','+20%')]):
   x=24+i*192
   tx(x+90,y-9,title,10,'Helvetica-Bold',copper if i==2 else navy,'center')
   draw(img,z[k][p]['op'] if p else [],x,y)
  if not j:rule(24,403,588,403)
 rule(24,717,588,717)
 tx(24,739,'2 inches  /  50.8 mm',9.5,'Helvetica-Bold')
 rule(24,755,168,755,1)
 for i in range(17):
  x=24+i*9;t=7 if i%8==0 else 4 if i%4==0 else 2
  rule(x,755-t,x,755+t,.8)
 tx(200,737,'Every outline measures 2½ × 3½ inches. Read from your usual seat.',10,'Helvetica-Bold')
 tx(200,753,'The trials change the play text and its layout. The Christmas deck is unchanged.',9.2)
 c.showPage();c.save()
 print(fn,Path(fn).stat().st_size)
if __name__=='__main__':first()
