"""Hypertext • Babel Alpha. Poker folios at 300 ppi. Input art never moves."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageChops, ImageFilter
import json,math,random,hashlib,csv
from functools import lru_cache
D=Path(__file__).resolve().parent
R=D.parent
S=R/'parchment-20261215'
K=S/'Parchment'
F=Path('/home/cap/Code/Hypertext-Game/assets/fonts')
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
artlog={}
guides={}
for key,n in [('Face',3116003182),('Back',3265563072)]:
 p=Path('/home/cap/.hermit/primes/cap/operator-media')/f'op-img-{n}.png'
 a=Image.open(p).convert('RGBA')
 assert a.size==(3075,1125)
 for x in (787,1537,2287):
  assert all(a.getpixel((x,i))[1]>a.getpixel((x,i))[0] for i in (270,810))
 guides[key]=digest(p)
files={r['ID']:r for r in csv.DictReader((K/'Inventory.csv').open(encoding='utf-8-sig'))}
assert sum(x['Use as']=='Front' for x in files.values())==120
for row in files.values():assert digest(K/row['PNG file'])==row['SHA-256']
navy='#192842'; teal='#113f3c'; ink='#1b2534'; brass='#855016'; bright='#f6d399'; sand='#c69754'; white='#fff6df'; paper='#fff4dc'
@lru_cache(None)
def face(sz,kind='r'):
 return ImageFont.truetype(str(F/('Liberation'+{'r':'Serif-Regular','b':'Serif-Bold','i':'Serif-Italic','a':'Sans-Regular'}[kind]+'.ttf')),size=sz)
@lru_cache(None)
def source(i):
 p=S/f'printA/native/w{i:03}.png'
 if i<0:
  v=next(x for x in json.loads((R/'christmas-2026/checks/deck.json').read_text()) if x['deck']=='lots' and x['id']==-i)
  p=Path('/home/cap/Code/Hypertext/.worktrees/christmas-2026')/v['source']
  assert digest(p)==v['source_sha256']
 im=Image.open(p).convert('RGB')
 assert im.size==(1024,1536)
 artlog[str(i)]=dict(file=str(p),sha256=digest(p))
 return im
def art(i,w,h,box=(81,257,942,495)):
 return ImageOps.fit(source(i).crop(box),(w,h),method=Image.Resampling.LANCZOS)
def texture():
 rng=random.Random(71219)
 bg=Image.new('L',(3075,1125),172)
 for x,y,a in ((21,8,.48),(64,23,.25),(234,85,.13),(670,245,.08),(3075,1125,.1)):
  v=Image.frombytes('L',(x,y),rng.randbytes(x*y)).resize(bg.size,Image.Resampling.BICUBIC)
  bg=Image.blend(bg,v,a)
 return ImageOps.colorize(bg,'#eed4a4','#fffdf2',mid='#fff3da')
def line(x,y,u,v,c=sand,w=2): draw.line((x,y,u,v),fill=c,width=w)
def jewel(x,y,r,c):draw.polygon([(x-r,y),(x,y-r),(x+r,y),(x,y+r)],c)
def put(x,y,s,z=40,k='r',col=ink,align='l',space=0):
 f=face(z,k)
 w=f.getlength(s) if not space else sum(f.getlength(ch) for ch in s)+space*(len(s)-1)
 l=round(x-{'c':w/2,'r':w,'l':0}[align]);r=round(l+w)
 if not space:
  bx=draw.textbbox((l,y),s,font=f,anchor='lt')
  draw.text((l,y),s,font=f,anchor='lt',fill=col)
 else:
  # fixed baseline for all characters
  t=l
  for ch in s:
   draw.text((round(t),y),ch,font=f,anchor='lt',fill=col)
   t+=f.getlength(ch)+space
  bx=[l,y,r,y+z]
 rec.append(dict(panel=tag,txt=s,px=z,box=[bx[0]-start,bx[1]-38,bx[2]-start,bx[3]-38]))
def band(x,y,w,h,i):
 if not i:return
 im.paste(art(i,w,h),(x,y))
 draw.rectangle((x,y,x+w-1,y+h-1),outline=sand,width=3)
def cover(i,name,sub):
 x=start; c=x+375; top=38
 draw.rectangle((0,0,x+749,1124),fill=tint)
 for off,rad,col,th in [(44,42,bright,3),(56,33,sand,2)]:
  draw.rounded_rectangle((x+off,top+off,x+750-off,top+1050-off),radius=rad,outline=col,width=th)
 for u in [x+56,x+694]:
  for y in [94,1032]:jewel(u,y,12,bright)
 put(c,123,'BABEL   /   ALPHA',32,'a',bright,'c',5)
 put(c,188,'Hypertext',128,'b',white,'c')
 for t in (-1,1):
  line(c+t*35,315,c+t*245,315,sand)
  jewel(c+t*252,315,6,bright)
 jewel(c,315,12,bright)
 def arch(w,h):
  a=Image.new('L',(w,h));d=ImageDraw.Draw(a)
  d.ellipse((0,0,w-1,w-1),fill=255);d.rectangle((0,w//2,w-1,h-1),fill=255);return a
 for m,col in [(20,bright),(16,tint),(5,sand),(0,None)]:
  w=462+2*m;h=358+2*m
  picture=art(i,w,h,(150,249,874,507)) if not col else Image.new('RGB',(w,h),col)
  im.paste(picture,(c-w//2,357-m),arch(w,h))
 line(c-277,720,c+277,720,bright,5)
 for v in (-1,1):
  jewel(c+277*v,721,9,bright);jewel(c+248*v,590,9,bright)
 put(c,770,name,70,'b',white,'c')
 put(c,860,sub,43,'i',white,'c')
 line(c-224,935,c+224,935,sand)
 put(c,963,('I' if i==2 else 'II')+'   /   OPEN FLAT',30,'a',bright,'c',4)
def wrap(s,f,width):
 words=s.split();out=[];row=''
 for v in words:
  q=(row+' '+v).strip()
  if f.getlength(q)>width and row:out.append(row);row=v
  else:row=q
 if row:out.append(row)
 if len(out)>1 and len(out[-1])<9:
  a,_,b=out[-2].rpartition(' ')
  if a and f.getlength(b+' '+out[-1])<=width:out[-2]=a;out[-1]=b+' '+out[-1]
 return out
def grid(x,y,kind):
 header,*data=grids[kind]
 step={'lot':54,'cost':53,'match':52,'goal':57,'zones':58}[kind]
 xc=[x+16,x+400,x+575] if kind not in ['match','zones','goal'] else [x+84,x+626] if kind=='match' else [x+16,x+620]
 for j,row in enumerate([header]+data):
  shade=tint if j==0 else ('#f3e0bd' if j%2 else '#fff7e5')
  t=y+j*step
  draw.rectangle((x,t,x+643,t+step-1),fill=shade)
  if kind=='match' and j:
   box=cuts[j-1]
   im.paste(art(-2,45,45,box),(x+14,t+3))
  for m,(xx,s) in enumerate(zip(xc,row)):
   put(xx,t+(10 if j==0 else 8),s,31 if j==0 else 36 if kind=='match' else 38,'a' if j==0 else 'b' if m else 'r',white if j==0 else tint,'l' if m==0 else 'r' if len(xc)==2 else 'c')
 return step*(len(data)+1)

