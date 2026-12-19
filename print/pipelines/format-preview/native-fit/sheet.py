"""Evidence for the book and card designer. Does not output game faces."""
from native import *
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
import subprocess
for f,n in zip('RBA',['Serif-Regular','Serif-Bold','Sans-Regular']):
 fm.registerFont(TTFont(f,'/home/cap/Code/Hypertext-Game/assets/fonts/Liberation'+n+'.ttf'))
navy='#182A45';green='#14584E';ink='#202B3B';gold='#80501A';paper='#FBF6EB';red='#903C28'
p=D/'Hypertext-Placement-Notes.pdf'
c=canvas.Canvas(str(p),pagesize=(612,792),invariant=1)
c.setTitle('Hypertext   /   Original lettering   •   Placement notes')
c.setAuthor('Hypertext')
def label(x,y,s,f='R',z=11,k=ink,lim=544):
 assert fm.stringWidth(s,f,z)<lim,(s,fm.stringWidth(s,f,z))
 c.setFillColor(HexColor(k));c.setFont(f,z);c.drawString(x,792-y,s)
def rule(x,y,X,Y,k=gold):
 c.setLineWidth(.65);c.setStrokeColor(HexColor(k));c.line(x,792-y,X,792-Y)
def rect(x,t,w,h,k):
 c.setFillColor(HexColor(k));c.rect(x,792-t-h,w,h,stroke=0,fill=1)
def draw(im,x,y,w,h):
 c.drawImage(ImageReader(im),x,792-y-h,w,h)
def title(i,s,sub):
 label(34,34,'H Y P E R T E X T     /     B A B E L    A L P H A', 'A',9,gold)
 label(468,34,'STUDY 02     /     %d of 1'%i,'A',9,gold,109)
 rule(34,45,578,45)
 label(34,76,s,'B',24,navy)
 label(34,96,sub,'R',12)
title(1,'Giving the recipes a second line','Read each row from left to right. The plus at the start of row two continues the same recipe.')
plans=json.loads((D/'diagrams.json').read_text())
for col,(n,x) in enumerate([('original',34),('15',218),('20',402)]):
 label(x,124,['Christmas','+15%','+20%'][col],'B',14,navy)
 for i,k in enumerate(['l027','l029','l019']):
  im=get(k,True);y=151+i*140
  if not col:label(x,y-6,cards[k]['label'].title(),'B',12,green if i<2 else red)
  rect(x,y,176,82,paper)
  unit=scale*72/300
  if not col:
   q=[115,732,920,965] if k=='l027' else [115,732,920,928]
   w,h=unit*width(q),unit*height(q)
   draw(im.crop(q),x+88-w/2,y+41-h/2,w,h)
  else:
   data=plans[k][n];T,B=data['inner']
   for q,l,t,w,h in data['placement']:
    assert abs(w/width(q)-1-int(n)/100)<1e-5 and abs(h/height(q)-1-int(n)/100)<1e-5
    X=x+88+(l-516)*unit;Y=y+41+(t-(T+B)/2)*unit
    assert x<=X and X+w*unit<x+176 and y<=Y and Y+h*unit<y+82
    draw(im.crop(q),X,Y,w*unit,h*unit)
for i,t in enumerate(['The last two slots stay under one brace. Use one of each type and an extra pair of one type.',
 'Count three VERBs, two NAMEs and two NOUNs across the two rows.',
 'The source lacks a plus between the two ADJECTIVEs. Both slots count. The missing mark still needs repair.']):
 label(34,249+i*140,t,'R',11,red if i==2 else ink)
rule(34,549,578,549)
label(34,576,'Why a clean break matters','B',17,navy)
im=get('w052',True)
draw(im.crop((231,683,291,749)),34,591,87,95.7)
label(137,607,'HOVER    /    ENLARGED DETAIL','A',9,gold,430)
for i,t in enumerate(['The dot of the i in “in” touches the p of “top”. A cut between the lines',
 'would take the dot with it. Keep the original intact until the lettering can',
 'be separated safely in a complete card revision.']):
 label(137,628+i*16,t,'R',12,ink,430)
rule(34,707,578,707)
label(34,730,'US Letter at actual size','B',11,navy,160)
rule(34,748,178,748,navy)
for x in (34,106,178):rule(x,743,x,753,navy)
label(34,766,'2 inches   /   50.8 mm','A',9,navy,157)
for i,s in enumerate(['The diagrams above use the card’s print scale. The photo detail is enlarged.',
 'These crops explain placement only. A complete face and a private reading',
 'test on paper are still required.']):
 label(210,731+i*15,s,'R',10.8,ink,366)
c.showPage();c.save()
subprocess.run(['pdftoppm','-singlefile','-r','144','-png',p,D/'notes'],check=True)
m=Image.open(D/'notes.png').convert('RGB')
assert m.size==(1224,1584)
assert all(max(m.getpixel((x,1496)))<212 for x in range(68,356))
a=Image.open(D/'additional.png');review=Image.new('RGB',(1720,1600),'white')
review.paste(m,(0,0))
for j in range(4):
 crop=a.crop((0,j*200,840,(j+1)*200))
 review.paste(crop.resize((490,117)),(1228,50+j*150))
for j,k in enumerate(['w052','w003','w004','w054']):
 im=get(k,True)
 review.paste(im.crop((64,650,972,786)).resize((490,74)),(1228,700+j*114))
review.save('inspection.png')
print('Ruler verified. Placement notes use diagram fragments. Zero card faces in output.')

