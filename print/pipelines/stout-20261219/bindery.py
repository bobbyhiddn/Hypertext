from PIL import Image as I, ImageDraw, ImageFont, ImageOps, ImageFilter, ImageChops, ImageColor
from pathlib import Path
from functools import lru_cache
import random,math,hashlib,json,csv
from math import cos,sin,pi,sqrt
D=Path(__file__).parent.resolve()
H=Path('/home/cap/deliveries/hypertext')
K=H/'parchment-20261215/Parchment'
P=H/'poker-folios-20261219'
F=Path('/home/cap/Code/Hypertext-Game/assets/fonts')
dest=D/'print'
C=D/'checks'
lan=I.Resampling.LANCZOS
navy='#11233d'; deep='#0a172b'; mallard='#0c3b3c'; gold='#e4b669'; pale='#ffe1a0'; glint='#ffefbd'; ivory='#fff0d1'; brass='#a87837'; sea='#599488'
def hexhash(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def line(d,pts,c=gold,t=3):d.line([(round(x),round(y)) for x,y in pts],fill=c,width=t,joint='curve')
def dot(d,x,y,r,c=gold):
 d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def gem(d,x,y,r,c=gold,v=1):
 d.polygon([(x-r,y),(x,y-r*v),(x+r,y),(x,y+r*v)],fill=c)
def star(d,x,y,r,c=pale,n=8):
 pts=[]
 for i in range(n*2):
  a=i*pi/n; k=r*(.24 if i%2 else .62 if i%4 else 1)
  pts.append((x+cos(a)*k,y+sin(a)*k))
 d.polygon(pts,c);dot(d,x,y,max(1,r*.09),deep)
def rule(d,x,y,w,r=11):
 for s in [-1,1]:
  line(d,[(x+s*22,y),(x+s*w,y)],brass,2)
  gem(d,x+s*w,y,5,pale);dot(d,x+s*24,y,3,pale)
 star(d,x,y,r,pale)
def cloth(w,h,green=False,seed=133):
 rng=random.Random(seed)
 tone=I.new('L',(w,h),151)
 for size,a in [(226,.25),(64,.13),(14,.07),(4,.046),(1,.056)]:
  k,l=math.ceil(w/size),math.ceil(h/size)
  g=I.frombytes('L',(k,l),rng.randbytes(k*l)).resize((w,h),I.Resampling.BICUBIC)
  tone=I.blend(tone,g,a)
 shade=I.radial_gradient('L').resize((w,h),I.Resampling.BICUBIC)
 tone=ImageChops.subtract(tone,shade,scale=1.38,offset=108)
 return ImageOps.colorize(tone,*(['#041921','#22645a','#0d3738'] if green else ['#070f20','#25486a','#10253f']))
def dust(im,n,seed=682):
 d=ImageDraw.Draw(im);rand=random.Random(seed)
 for _ in range(n):
  x=rand.randrange(im.width);y=rand.randrange(im.height)
  if rand.random()>.94:star(d,x,y,rand.choice((5,7,9,10)),rand.choice((brass,sea,gold)))
  else:dot(d,x,y,rand.choice((1,1,1,2)),rand.choice((brass,'#44616b','#6d817b','#b2a07a')))
def leaf(d,x,y,a,l,b,c):
 def point(u,v):return (x+l*cos(a)*u-b*sin(a)*v,y+l*sin(a)*u+b*cos(a)*v)
 pts=[point(j/10,sin(j*pi/10)) for j in range(11)]+[point(j/10,-sin(j*pi/10)) for j in range(9,0,-1)]
 d.polygon(pts,c)
 if l>=28:line(d,[point(0,0),point(.72,.16)],navy,2)
def spray(d,x,y,a,L,side):
 def p(t):
  return (x+L*(t*cos(a)-side*.21*t*t*sin(a)),y+L*(t*sin(a)+side*.21*t*t*cos(a)))
 line(d,[p(k/30) for k in range(31)],gold,3)
 for j in range(1,8):
  t=j/8
  for s in (1,-1):
   u,v=p(t+(s*.014))
   leaf(d,u,v,a+side*t*.4+s*.69,L*(.24-.09*t),L*.042,(gold if j%2 else pale) if s==side else brass)
  if j in [2,4,6]:
   u,v=p(t-.04);dot(d,u,v,5,pale)
 leaf(d,*p(1),a+.46*side,L*.17,L*.044,pale)
def frame(im,pad=26,rich=True):
 w,h=im.size;d=ImageDraw.Draw(im)
 for k,col,t in [(pad,brass,3),(pad+9,gold,4),(pad+20,brass,2)]:
  n=32; x=w-1-k;y=h-1-k
  line(d,[(k+n,k),(x-n,k),(x,k+n),(x,y-n),(x-n,y),(k+n,y),(k,y-n),(k,k+n),(k+n,k)],col,t)
 for i in (1,-1):
  for j in (1,-1):
   x=pad+34 if i==1 else w-pad-35;y=pad+34 if j==1 else h-pad-35
   gem(d,x,y,22,gold);gem(d,x,y,18,deep);star(d,x,y,17,glint)
   if rich:
    a=0 if i==1 else pi
    spray(d,x+18*i,y+2*j,a,115,i*j)
    spray(d,x+2*i,y+18*j,j*pi/2,115,-i*j)
@lru_cache(None)
def font(size,kind):
 return ImageFont.truetype(str(F/f"Liberation{dict(b='Serif-Bold',r='Serif-Regular',i='Serif-Italic',s='Sans-Regular')[kind]}.ttf"),size)
records=[]
def label(im,xy,txt,z,k='b',color=ivory,track=0,lim=None,foil=False):
 f=font(z,k); adv=(sum(f.getlength(ch) for ch in txt)+(len(txt)-1)*track) if track else f.getlength(txt)
 g=I.new('L',(int(adv+z*2),z*2));d=ImageDraw.Draw(g);a=z
 for ch in (txt if track else [txt]):
  d.text((a,z*1.15),ch,font=f,anchor='ls',fill=255);a+=f.getlength(ch)+track
 g=g.crop(g.getbbox());x=round(xy[0]-g.width/2);y=round(xy[1]-g.height/2)
 if lim:assert g.width<=lim,(txt,g.size,lim)
 assert x>0 and y>0 and x+g.width<im.width and y+g.height<im.height,(txt,x,y)
 records.append([txt,z,im.size,(x,y,x+g.width,y+g.height)])
 if foil:
  im.paste(deep,(x+3,y+5,x+3+g.width,y+5+g.height),g)
  im.paste(brass,(x,y+2,x+g.width,y+2+g.height),g)
  ink=ImageOps.colorize(I.linear_gradient('L').resize(g.size),ivory,'#dfa755','#ffe7b2')
  im.paste(ink,(x,y),g)
 else:im.paste(color,(x,y,x+g.width,y+g.height),g)
def scene(n):
 return I.open(H/f'parchment-20261215/printA/native/w{n:03d}.png').convert('RGB').crop((85,264,939,494))
def patharc(w,h,r):
 return [(round(i),round(h-r*sqrt(max(0,1-((i-w/2)/(w/2))**2)))) for i in range(w+1)]

