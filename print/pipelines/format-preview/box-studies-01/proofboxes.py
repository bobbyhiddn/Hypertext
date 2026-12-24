from cards import *
from proof import Canvas,HexColor,ImageReader,fm
from PIL import ImageFont
import subprocess
names=['Original','D   Full width','E   Two steps','F   Two columns']
descs=['Christmas print','One continuous rule','Read down','Read left, then right']
title={'w003':'Mighty','w004':'Scatter'}
prompts={'w003':('Which cards can you take from Sheol?', 'Find the LORE threshold. Then read the Hebrew and Greek reference lines.'),
         'w004':('When do you draw another card?', 'Find the CONTEXT condition. Then read the end of the third fact and both Scripture references.')}
def page(d):
 dest=d/'Hypertext-Ability-Boxes.pdf'
 c=Canvas(str(dest),pagesize=(792,612),invariant=1)
 c.setTitle('Hypertext | Ability box studies D to F')
 c.setAuthor('Hypertext')
 def label(x,y,t,font='S',s=10,color='#183331',limit=747):
  assert fm.stringWidth(t,font,s)<limit,(t,limit)
  c.setFillColor(HexColor(color));c.setFont(font,s);c.drawString(x,612-y,t)
 def line(x,y,r,b,w=1,col='#AC7A36'):
  c.setLineWidth(w);c.setStrokeColor(HexColor(col));c.line(x,612-y,r,612-b)
 images=[]
 for k in ('w004','w003'):
  line(24,25,768,25,2)
  label(24,47,'H Y P E R T E X T     /     WORD CARDS                                  15% LARGER ABILITY     /     ORIGINAL LEARNING TYPE',s=10,color='#805021')
  label(24,84,title[k],'B',30)
  label(433,81,'Read each card at the same distance.','I',15)
  for i,tag in enumerate(['original','D','E','F']):
   x=24+188*i
   pic=Image.open(root/'draft01'/(k+'-original.png') if i==0 else d/(k+tag+'.png')).convert('RGB')
   assert pic.size==(750,1050)
   images.append(pixels(pic))
   label(x,114,names[i],'B',14,limit=180)
   label(x,131,descs[i],s=10,color='#805021',limit=180)
   c.drawImage(ImageReader(pic),x,214,180,252)
  line(24,415,768,415)
  label(24,447,prompts[k][0],'B',19)
  label(24,472,prompts[k][1],'R',13)
  label(24,498,'Compare the smallest marks with the original. Set aside any layout that makes them harder to read.','I',12)
  line(24,520,768,520,.7)
  line(25,550,169,550,1.5,'#183331')
  for x in [25,97,169]:line(x,544,x,556,1.5,'#183331')
  label(25,574,'2 inches   /   50.8 mm')
  label(265,551,'Print on landscape US Letter at 100%. Check the scale before comparing.',s=11,limit=495)
  label(265,575,'Study only     /     2.5 × 3.5 inches per card     /     300 pixels per inch',s=10,color='#805021')
  c.showPage()
 c.save()
 info=subprocess.check_output(['pdfimages','-list',str(dest)]).decode().splitlines()[2:]
 assert len(info)==8 and all(q.split()[3:5]==['750','1050'] and q.split()[12:14]==['300','300'] for q in info),info[:1]
 subprocess.run(['pdfimages','-png',str(dest),str(d/'verify')],check=True)
 assert images==[pixels(Image.open(f).convert('RGB')) for f in sorted(d.glob('verify-*.png'))]
 for k in plans:
  card=Image.new('RGB',(828,963),'#F9F5EC');dr=ImageDraw.Draw(card)
  def txt(x,y,s,n,bold=True,col='#183331'):
   font=ImageFont.truetype('/home/cap/Code/Hypertext-Game/assets/fonts/Liberation'+('Serif-Bold' if bold else 'Sans-Regular')+'.ttf',n)
   assert x+dr.textlength(s,font=font)<820
   dr.text((x,y),s,font=font,fill=col)
  txt(30,21,title[k]+'   /   Ability boxes',37)
  txt(31,72,'Same lettering at +15% in all three designs',23,False,'#825625')
  for i,name in enumerate(names):
   y=116+i*210
   txt(31,y,name,27)
   txt(433,y+5,descs[i],21,False,'#825625')
   pic=Image.open(root/'draft01'/(k+'-original.png') if i==0 else d/(k+'DEF'[i-1]+'.png'))
   card.paste(pic.crop((0,432,750,534)),(39,y+58)) if i==0 else card.paste(pic.crop((0,432,750,580)),(39,y+41))
  card.save(d/(title[k]+'-panels.png'))
if __name__=='__main__':page(here/sys.argv[1])
