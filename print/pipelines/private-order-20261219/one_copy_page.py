from check_one_copy import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
out='Hypertext-One-Copy.pdf'
c=Canvas(out,pagesize=(612,792),pageCompression=1)
c.setTitle('Hypertext Towerfall | One family copy')
c.setAuthor('Hypertext')
ink='#132D46'
teal='#076259'
sub='#425467'
gold='#895916'
red='#973A22'
reg='Helvetica'
bold='Helvetica-Bold'
def line(y,x=32,x2=580,colour='#D1D9D9'):
 c.setStrokeColor(HexColor(colour))
 c.setLineWidth(.55)
 c.line(x,y,x2,y)
def tx(x,y,s,sz=10,font=reg,col=ink,end=580,url=None):
 w=c.stringWidth(s,font,sz)
 assert x+w<=end+.04 and 15<y<778,(s,x+w,end)
 c.setFont(font,sz)
 c.setFillColor(HexColor(col))
 c.drawString(x,y,s)
 if url:
  line(y-2,x,x+w,col)
  c.linkURL(url,(x-1,y-4,x+w+1,y+sz),thickness=0)
def preview(key,x,y,w,h):
 with Image.open(D[key]['evidence']) as z:
  im=z.convert('RGB')
  if key.startswith(('Learn','Table')):im=im.crop((38,38,863,1463))
  if key=='Box-top':im=im.crop((894,906,2706,2094)).rotate(90,expand=True)
  if key=='Insert-outside':im=im.crop((1336,1628,2189,3091))
  if key[0] in ['H','G'] and key.endswith('face'):im=im.crop((35,35,265,265))
  im.thumbnail((int(w*5),int(h*5)),Image.Resampling.LANCZOS)
  a,b=im.width/5,im.height/5
  c.drawImage(ImageReader(im),x-a/2,y-b/2,a,b)
tx(32,754,'H Y P E R T E X T     /     T O W E R F A L L',9,bold,gold)
tx(444,754,'Open the private game',10,bold,teal,url=order['game'])
line(742)
tx(32,709,'What goes in one copy',29,'Times-Bold')
tx(446,710,'HOLD FOR PROOFS',10,bold,red)
tx(32,688,'Saved editor list   /   19 Dec 2026 at 11:25 a.m. ET      •      $54.23 before shipping and tax',10,reg,sub)
tx(32,668,'Each row says 1. Eight contain parts. Open any underlined name to see its printer record.',11,bold)
line(653)
tx(32,637,'ART',8.5,bold,sub)
tx(101,637,'PRINTER ROW',8.5,bold,sub)
tx(337,637,'CONTENTS OF ONE COPY',8.5,bold,sub)
data=[
 ([], '0 folios', 'Empty entry. The printer flags its back.'),
 (['Learn-face','Table-face'],'2 folded guides','First Chapter and At the Table, each two-sided.'),
 (['W001','W-back'],'90 Word cards','One per design. Shared blue back.'),
 (['L007','L-back'],'30 Lot cards','One per design. Shared green back.'),
 (['Box-top'],'1 outer box','Blue lid and base. Medium Pro is a suggestion.'),
 (['Insert-outside'],'1 tray inside the box','The printer calls this a tuck box in its warning.'),
 (['Rings-face'],'1 punchout with 3 pieces','Record Wreath, Empty Wreath and starter arrow.'),
 (['H01-face','H22-face'],'22 Hebrew coins','Aleph through Tav. One of each, paired backs.'),
 (['G01-face','G24-face'],'24 Greek coins','Alpha through Omega. One of each, paired backs.')]
for i,(keys,t,d) in enumerate(data):
 y=627-44*i
 if not i:
  c.setFillColor(HexColor('#FFF1E5'))
  c.rect(29,y-44,554,44,fill=1,stroke=0)
  tx(34,y-25,'EMPTY',9,bold,red)
 line(y)
 for j,key in enumerate(keys):
  preview(key,60 if len(keys)==1 else 46+28*j,y-22,43 if len(keys)==1 else 24,35)
 tx(101,y-18,names[i],10.4,bold,teal if i else red,332,urls[i])
 f=len(bygroup[i])
 tx(101,y-33,(str(f)+' saved image'+('s' if f!=1 else '')) if f else 'Outside the print kit',9,reg,sub)
 tx(337,y-18,t,11,bold,ink if i else red)
 tx(337,y-33,d,9.6,reg,sub)
line(231)
tx(32,212,'223 saved images match 222 files. The Bullseye uses the same artwork on both sides.',10.5,bold)
tx(32,197,'Bring paper and a pencil to track scores, Portion uses and Redeem. The game has no printed score pad.',10,reg,sub)
line(184)
tx(32,160,'Before paying',17,'Times-Bold')
tx(32,140,'01',10,bold,gold)
tx(56,140,'Clear the empty Poker Folio warning. Both guides belong in Tarot. Leave the Poker artwork blank.',10)
tx(32,120,'02',10,bold,gold)
tx(56,120,'Review each proof. Lot headings, CARD COUNT and footers cross the safety line. Check FLOOD too.',10)
tx(32,100,'03',10,bold,gold)
tx(56,100,'Unpunched boards are wider than the tray. They may ship alongside the box and raise postage.',10)
tx(56,85,'Fit after punching still needs a physical test. Check the final total and delivery estimate for one copy.',10)
line(65)
for x,label,url in [(32,'Proof guide','https://help.thegamecrafter.com/article/689-how-to-proof-your-images'),(150,'Tray dimensions','https://www.thegamecrafter.com/make/products/SmallStoutTarotInsert'),(288,'Packing policy','https://help.thegamecrafter.com/article/43-will-these-parts-fit-into-this-box'),(440,'Order information','https://help.thegamecrafter.com/article/429-how-to-order-your-game')]:
 tx(x,41,label,10,bold,teal,url=url)
c.showPage()
c.save()

