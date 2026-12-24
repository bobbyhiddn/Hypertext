from reportlab import rl_config
rl_config.useA85=0
from contacts import *
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fonts
from reportlab.pdfbase.ttfonts import TTFont
import subprocess
for face,name in zip('RBIA',['Serif-Regular','Serif-Bold','Serif-Italic','Sans-Regular']):
 fonts.registerFont(TTFont(face,'/home/cap/Code/Hypertext-Game/assets/fonts/Liberation'+name+'.ttf'))
navy='#182A45';green='#14584E';inktext='#182536';ivory='#FCF8EF';gold='#845217'
sand='#BD9859';tea='#F3E9D5';red='#873627';wine='#232035';charcoal='#322B27'
pdf=home/'Hypertext-Spacing-Study.pdf'
c=canvas.Canvas(str(pdf),pagesize=(612,792),invariant=1,pageCompression=1)
c.setTitle('Hypertext  /  Reading the cards  /  Original lettering, study 03')
c.setAuthor('Hypertext')
xs=[24,216,408]
drawn=[];labels=[]
def line(x,y,r,b,col=sand,w=.6):
 c.setStrokeColor(HexColor(col));c.setLineWidth(w);c.line(x,792-y,r,792-b)
def rect(x,t,w,h,col):
 c.setFillColor(HexColor(col));c.rect(x,792-t-h,w,h,stroke=0,fill=1)
def put(x,y,s,face='R',pt=11.5,col=inktext,lim=564,align='left'):
 w=fonts.stringWidth(s,face,pt)
 assert w<=lim+.05,(s,w,lim)
 if align=='center':x-=w/2
 if align=='right':x-=w
 assert x>=20 and x+w<=592.1 and y<=768,(x,y,w,s)
 c.setFont(face,pt);c.setFillColor(HexColor(col));c.drawString(x,792-y,s)
 labels.append([c.getPageNumber(),s,x,y,face,pt,w])
def block(x,y,s,lim,pt=11.5,lead=14.2,face='R',color=inktext):
 now=[]
 for tok in s.split():
  if fonts.stringWidth(' '.join(now+[tok]),face,pt)>lim:
   put(x,y,' '.join(now),face,pt,color,lim);y+=lead;now=[]
  now.append(tok)
 if now:put(x,y,' '.join(now),face,pt,color,lim)
 return y
def picture(m,x,y,w,kind,ref):
 h=m.height*w/m.width
 assert 20<=x and x+w<=592.01 and y>=50 and y+h<=710,(kind,x,y,w,h)
 c.drawImage(ImageReader(m),x,792-y-h,w,h,mask='auto')
 drawn.append([c.getPageNumber(),kind,ref,x,y,w,h,m.width,m.height,sha256(m.tobytes()).hexdigest()])
def face(k,x,y=112):picture(get(k),x,y,180,'Christmas',k)
def start(i,title,subtitle):
 rect(0,0,612,792,ivory)
 put(24,32,'H Y P E R T E X T     /     B A B E L    A L P H A','A',9.5,gold)
 put(588,32,'ORIGINAL LETTERING     /     03     ·     %d OF 4'%i,'A',9,gold,270,'right')
 line(24,44,588,44)
 put(24,75,title,'B',26,navy)
 put(24,96,subtitle,'R',12,inktext)
def end(note):
 line(24,709,588,709)
 put(24,730,'US Letter   /   Actual size   /   100%','B',11,navy,181)
 line(24,747,168,747,navy,1)
 for x in [24,96,168]:line(x,742,x,752,navy,.8)
 put(24,766,'2 inches     /     50.8 mm','A',9,navy)
 assert block(216,731,note,372,11.2,14.4)<=767
 c.showPage()
