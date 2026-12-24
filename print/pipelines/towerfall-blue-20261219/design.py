"""Hypertext • Towerfall. Tarot folios at 300 ppi. Input art never moves."""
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
for key in ['Face','Back']:
 p=D/'ref'/('tarotfolio-'+key.lower()+'.png')
 a=Image.open(p).convert('RGBA')
 assert a.size==(3375,1500)
 for x in (862,1687,2512):
  assert all(a.getpixel((x,i))==(102,166,95,255) for i in (270,810,1140))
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
 bg=Image.new('L',(3375,1500),172)
 for x,y,a in ((22,10,.48),(64,29,.25),(234,104,.13),(670,298,.08),(3375,1500,.1)):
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
import tower
def cover(i,name,sub):
 original,lines=tower.cover(sheet)
 bg=tower.ocean(sheet,863,1500)
 bg.paste(original,(38,38))
 im.paste(bg,(0,0))
 for txt,z,box in lines:
  rec.append(dict(panel=tag,txt=txt,px=z,box=box))
 p=tower.parent(sheet)
 artlog['parent'+str(sheet)]=dict(file=str(p),sha256=digest(p))
def banner(x,section,i):
 base=tower.ocean(sheet,825,156)
 # The printed top and lower hems run into bleed. The panel number is always within the fold.
 a=tower.rail(sheet,825,28)
 base.paste(a,(0,48))
 im.paste(base,(start,0))
 put(x,97,section,35,'a',tower.light[sheet],'l',3)
 put(x+705,97,('I' if sheet==0 else 'II')+'  /  %02d'%i,36,'b',tower.light[sheet],'r')
 med=tower.seal(sheet,70)
 tower.mid(im,med,x+478,116,6)
 im.paste(tower.ocean(sheet,825,68),(start,1432))
 im.paste(a,(start,1432))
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
gstep=dict(lot=69,cost=67,match=62)
def grid(x,y,kind):
 header,*data=grids[kind];step=gstep[kind]
 xc=[x+17,x+448,x+636] if kind!='match' else [x+97,x+686]
 for j,row in enumerate([header]+data):
  shade=tint if j==0 else ('#f1dfbb' if j%2 else '#fff9ec')
  t=y+j*step
  draw.rectangle((x,t,x+704,t+step-1),fill=shade)
  if kind=='match' and j:im.paste(art(-2,51,51,cuts[j-1]),(x+17,t+5))
  for m,(xx,s) in enumerate(zip(xc,row)):
   put(xx,t+(14 if j==0 else 12),s,36 if j==0 else 41 if kind=='match' else 43,'a' if j==0 else 'b' if m else 'r',white if j==0 else tint,'l' if m==0 else 'r' if len(xc)==2 else 'c')
 return step*(len(data)+1)
