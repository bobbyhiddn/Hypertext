"""Same-scale mockup from the actual trimmed card and the folio faces."""
import csv, random
from pathlib import Path
from PIL import Image,ImageChops,ImageDraw,ImageFont,ImageFilter,ImageOps
D=Path(__file__).resolve().parent
folder=D.parent/'parchment-20261215/Parchment'
F=Path('/home/cap/Code/Hypertext-Game/assets/fonts')
W,H=1736,996
sheet=Image.new('RGB',(W,H),'#f6edda')
draw=ImageDraw.Draw(sheet)
navy='#192842';gold='#83541d';green='#113f3c'
def say(s,x,y,size,ink=navy,kind='Sans-Regular',anchor='lt'):
 f=ImageFont.truetype(str(F/('Liberation'+kind+'.ttf')),size)
 assert 0<=draw.textbbox((x,y),s,font=f,anchor=anchor)[0] and draw.textbbox((x,y),s,font=f,anchor=anchor)[2]<W
 draw.text((x,y),s,font=f,fill=ink,anchor=anchor)
say('Hypertext',75,41,65,navy,'Serif-Bold')
say('BABEL ALPHA     /     POKER FOLIOS',1660,49,23,gold,anchor='rt')
say('Folded to card size',1660,84,40,navy,'Serif-Bold',anchor='rt')
draw.line((75,142,1660,142),fill='#bb955b',width=2)
def part(im,x,type,caption,tint):
 y=187;w=490;h=686
 assert im.size==(750,1050)
 mask=Image.new('L',(w,h),0)
 ImageDraw.Draw(mask).rounded_rectangle((0,0,w-1,h-1),radius=24 if type=='card' else 4,fill=255)
 shadow=Image.new('L',sheet.size,0);shadow.paste(mask,(x+4,y+14))
 shadow=shadow.filter(ImageFilter.GaussianBlur(12)).point(lambda q:round(q*.29))
 sheet.paste('#3d2914',(0,0,W,H),shadow)
 if type!='card':
  for i in range(8,0,-1):
   sheet.paste('#b69c78' if i%2==0 else '#fff8e8',(x+i//3,y+i,x+i//3+w,y+i+h),mask)
 sheet.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y),mask)
 say(caption,x+w//2,921,29,tint,'Serif-Bold','mt')
inventory=csv.DictReader((folder/'Inventory.csv').open(encoding='utf-8-sig'))
card=folder/next(r['PNG file'] for r in inventory if r['ID']=='w002')
front=Image.open(card).convert('RGB');assert front.size==(825,1125)
part(front.crop((38,38,788,1088)),75,'card','BUILD   /   Word card',gold)
for x,i,n,caption,tint in [(623,1,'Learn','I   /   First Chapter',navy),(1171,2,'Table','II   /   At the table',green)]:
 im=Image.open(D/f'Upload/{i}-{n}-Face.png').convert('RGB')
 part(im.crop((38,38,788,1088)),x,'guide',caption,tint)
sheet.save(D/'Hypertext-Folded.jpg',quality=94,subsampling=0,optimize=True)
