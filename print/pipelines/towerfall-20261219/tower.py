from pathlib import Path
from PIL import Image as I, ImageDraw, ImageOps, ImageChops, ImageFont, ImageFilter, ImageEnhance
import json,csv,hashlib,math,random
from functools import lru_cache
D=Path(__file__).resolve().parent
H=D.parent
K=H/'parchment-20261215/Parchment'
R=Path('/home/cap/Code/Hypertext/.worktrees/christmas-2026')
F=Path('/home/cap/Code/Hypertext-Game/assets/fonts')
C=D/'checks'
P=D/'print'
lan=I.Resampling.LANCZOS
T=I.Transpose
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
allcards=json.loads((H/'christmas-2026/checks/deck.json').read_text())
inv={r['ID']:r for r in csv.DictReader((K/'Inventory.csv').open(encoding='utf-8-sig'))}
refs=[next(a for a in allcards if a['id']==0 and a['deck']==k) for k in ['cards','lots']]
def parent(n):return R/refs[n]['source']
@lru_cache(None)
def back(n):
 p=parent(n);q=K/inv['wl'[n]+'000']['PNG file']
 assert sha(p)==refs[n]['source_sha256'] and sha(q)==refs[n]['print_sha256']
 a=I.open(p).convert('RGB')
 assert a.size==(848,1264)
 return a
def trim(n):
 a=I.open(K/inv['wl'[n]+'000']['PNG file']).convert('RGB')
 return a.crop((38,38,788,1088))
metal=['#edc776','#ccdcd8']
light=['#fff5cd','#f1f9fa']
shade=['#080f24','#031d17']
@lru_cache(None)
def fnt(z,k):
 return ImageFont.truetype(str(F/('Liberation'+{'b':'Serif-Bold','i':'Serif-Italic','s':'Sans-Regular','r':'Serif-Regular'}[k]+'.ttf')),z)
def ink(im,x,y,s,z,kind='b',col='#fff9e9',track=0,limit=None):
 f=fnt(z,kind)
 text=I.new('L',(int(z*2+f.getlength(s)+len(s)*track),z*2))
 d=ImageDraw.Draw(text);u=z//2
 for part in ([s] if track==0 else s):
  d.text((round(u),int(z*1.23)),part,font=f,fill=255,anchor='ls')
  u+=f.getlength(part)+track
 text=text.crop(text.getbbox());w,h=text.size
 if limit:assert w<=limit,(s,z,w,limit)
 l=round(x-w/2);t=round(y-h/2);b=(l,t,l+w,t+h)
 assert l>0 and t>0 and l+w<im.width and t+h<im.height,(b,s)
 im.paste(col,b,text)
 return b
def ocean(n,w,h,seed=382):
 # Expand a quiet piece of the leather into a continuous field through the bleed.
 src=back(n).crop((381,208,472,330))
 base=ImageOps.fit(src,(w,h),method=I.Resampling.BICUBIC)
 base=I.blend(base,I.new('RGB',base.size,shade[n]),.60)
 rng=random.Random(seed)
 g=I.frombytes('L',(w,h),rng.randbytes(w*h))
 g=ImageOps.colorize(g,'#030815' if n==0 else '#010a07','#7791ac' if n==0 else '#4a917b')
 return I.blend(base,g,.06)
def fades(w,h,edge):
 def axis(z):return I.frombytes('L',(z,1),bytes(min(255,round(255*min(k,z-1-k)/edge)) for k in range(z)))
 return ImageChops.darker(axis(w).resize((w,h)),axis(h).transpose(T.ROTATE_90).resize((w,h)))
def mount(im,art,x,y,e=13):
 im.paste(art,(x,y),fades(*art.size,e))
def scaled(src,w):
 dest=src.resize((w,round(src.height*w/src.width)),lan)
 return dest.filter(ImageFilter.UnsharpMask(radius=1.15,percent=43,threshold=4)) if w>src.width else dest
def knot(n,w):
 return scaled(back(n).crop((212,1166,631,1208)),w)
def seal(n,w):
 return scaled(back(n).crop((302,551,546,767)),w)
def crown(n,w,upper=True):
 return scaled(back(n).crop((167,364,682,471) if upper else (168,819,688,929)),w)
def faceplate(n,w,h):
 im=ocean(n,w,h)
 a=scaled(back(n),w-46)
 mount(im,a,(w-a.width)//2,(h-a.height)//2,24)
 return im
def cover(n):
 im=ocean(n,825,1425)
 art=scaled(back(n),784)
 mount(im,art,20,26,18)
 lines=[]
 for label,b in [('HYPERTEXT',(175,372,675,460)), ('Emblem',(307,556,539,766)), ('TOWERFALL',(171,826,681,924))]:
  lines.append((label,0,[round(i*784/848)+(20 if j%2==0 else 26) for j,i in enumerate(b)]))
 title=['FIRST CHAPTER','AT THE TABLE'][n]
 sub=['Learn to play   /   2–6 players','Scoring   /   Close calls'][n]
 lines.append((title,56,ink(im,412,1253,title,56,'b',light[n],6,698)))
 lines.append((sub,43,ink(im,412,1340,sub,43,'i',metal[n],0,660)))
 return im,lines
def rail(n,w,h):
 a=back(n).crop((56,446,109,819)).transpose(T.ROTATE_90)
 a=scaled(a,round(h*373/53))
 out=I.new('RGB',(w,h))
 for j in range(0,w,a.width):
  out.paste(a if j//a.width%2==0 else ImageOps.mirror(a),(j,0))
 return out
def mid(im,t,x,y,edge=0):
 a=round(x-t.width/2);b=round(y-t.height/2)
 if edge:mount(im,t,a,b,edge)
 else:im.paste(t,(a,b))
 return a,b,a+t.width,b+t.height
def tray():
 # Both halves are cropped from a single proportionally scaled master.
 im=ocean(1,853,1463)
 m=scaled(back(1),663); x=426
 mount(im,m.crop((0,0,663,608)),95,23,9)
 mount(im,m.crop((0,617,663,m.height)),95,1074,12)
 # A narrow woven hem at each end. Keep the recess for the ribbon clear.
 for y in [632,1057]:
  mid(im,rail(1,588,27),x,y,5)
 for y in [861,1027]:
  mid(im,knot(1,323),x,y,4)
 for u in [69,783]:
  for t,h in [(72,563),(1053,337)]:
   a=rail(1,h,25).transpose(T.ROTATE_90)
   mount(im,a,u-12,t,5)
 ink(im,x,924,'In the beginning was the Word',45,'i',light[1],limit=669)
 ink(im,x,985,'JOHN 1:1',33,'s',metal[1],7)
 return im
def mock():
 out=I.new('RGB',(1900,1396),'#eee9df')
 ink(out,950,65,'CARD BACKS      /      PACKAGING      /      FOLIOS',32,'s',shade[0],6)
 for n in [0,1]:
  pair=[trim(n),tray() if n else faceplate(0,1188,1812),cover(n)[0]]
  names=['Lot back' if n else 'Word back','Tarot insert' if n else 'Small Stout lid','At the table' if n else 'First Chapter']
  for k,(q,txt) in enumerate(zip(pair,names)):
   q.thumbnail((510,520),lan);x=340+k*610;y=380+n*637
   out.paste(q,(x-q.width//2,y-q.height//2))
   ink(out,x,y+301,txt,37,'b',shade[n])
 out.save(C/'compare-draft.jpg',quality=94,subsampling=0)
if __name__=='__main__':mock()
