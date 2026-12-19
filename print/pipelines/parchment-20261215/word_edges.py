from PIL import Image,ImageChops
from pathlib import Path
from itertools import groupby
def runs(v):
 return [(t[0],t[-1]+1) for val,m in groupby(range(len(v)),key=lambda j:v[j])if val and (t:=list(m))]
def bands(im,x,r,start,end,th=102):
 ch=im.getchannel('R').crop((x,start,r,end))
 return [(start+l,start+t) for l,t in runs([ch.crop((0,i,r-x,i+1)).getextrema()[0]>th for i in range(end-start)]) if t-l>=2]
from collections import Counter
def areas(im,th=130):
 b=lambda x,r,y,t,lim=th:bands(im,x,r,y,t,lim)
 G=[b(100,735,78,110),b(107,725,161,212),b(107,722,377,416),b(105,727,418,441),b(105,727,453,473),b(120,700,1007,1047)]
 return G
def dark(im,x,r,y,t,th):
 a=im.getchannel('R').crop((x,y,r,t))
 return [(i+y,j+y) for i,j in runs([a.crop((0,k,r-x,k+1)).getextrema()[1]<th for k in range(t-y)]) if j-i>=4]
def info(im):
 f=dark(im,109,357,1020,1079,90)
 q=next((s for s in f if s[1]-s[0]>=8),None)
 return q,f,areas(im)
def word(im):
 q,f,G=info(im)
 offset=q[0]-1031
 assert offset in [0,3,6,9,12]
 # Fixed trim, fixed type. These spaces are between the title and its illustration,
 # the artwork and the stats, and the base of the facts and the footer.
 c=[max(u,key=lambda t:t[1]-t[0],default=(0,0)) for u in G[:5]]
 c[1]=(c[1][0],min(c[1][1],201-offset//2))
 c[4]=(c[4][0],min(c[4][1],471))
 counts=[max(0,y-x-z)for (x,y),z in zip(c,[4,5,4,4,4])]
 start=15+offset
 end=f[1][0]-1049
 foot=[t for t in G[5]if t[0]>=1007 and t[1]<=q[0]-4]
 out=[max(0,v-u-4) for u,v in foot]
 return offset,start,end,c,counts,foot,out
"""TGC candidate. Reclaim printed whitespace only, in whole rows. Never transform ink."""
import json,hashlib,sys
from concurrent.futures import ProcessPoolExecutor
D=Path(__file__).resolve().parent
P=D.parent/'print-prep-03'/'run01'
read=lambda f:json.loads(f.read_text())
src=read(P/'index.json')
sha=lambda b:hashlib.sha256(b).hexdigest()
def allocate(sections,guards,total):
 # Proportional allocation to unsused space, excluding the guarded margins
 cap=[max(0,b-a-g) for (a,b),g in zip(sections,guards,strict=True)]
 assert sum(cap)>=total,(sections,cap,total)
 selected=[0]*len(cap)
 for _ in range(total):
  j=max([i for i in range(len(cap)) if cap[i]>selected[i]],key=lambda i:(cap[i]/(1+selected[i]),cap[i]))
  selected[j]+=1
 return selected
def center(span,count):
 a,b=span
 x=(a+b-count)//2
 assert count>0 and a<=x<x+count<=b
 return x,x+count
def resolve(k,im):
 assert k.startswith('w') and k!='w000'
 o,_,_,top,_,bottom,_=word(im)
 start=14+o
 end=7+o
 fg,ff,_=info(im)
 end=ff[1][0]-1050
 special={34:5,36:6,76:8}
 n=special.get(int(k[1:]),0)
 cuts=[]
 if n:
  # The text occupies the centre. The round emblem and cost sit on the sides.
  # Use the blank paper under them rather than removing rows through either icon.
  for l,r,lo,hi in [(0,195,165,195),(195,600,118,159),(600,825,162,195)]:
   air=bands(im,max(l,98),min(r,731),lo,hi,133)
   sl=max(air,key=lambda v:v[1]-v[0])
   assert sl[1]-sl[0]>=n+5,(k,sl)
   cuts.append((l,r,*center(sl,n)))
 take=allocate(top,[4,5,4,4,4],start-n)
 cuts += [(0,825,*center(span,h)) for span,h in zip(top,take)if h]
 # Remove only plain parchment above the footer band. Keep parchment at each side
 # of the cut wherever possible. The small emblem at right stays intact.
 above=sorted(bottom,key=lambda x:-x[1])
 t=min(max(0,end-5),sum(max(0,b-a-3)for a,b in above))
 if end-t>8:t=end-8
 if t:
  take=allocate(above,[1]*len(above),t)
  cuts += [(0,825,*center(span,h))for span,h in zip(above,take) if h]
 return start,t,cuts,(fg[1]-1,ff[1][0]+1,end-t)
def render(k,im):
 start,t,cuts,footer=resolve(k,im)
 out=Image.new('RGB',im.size,im.getpixel((0,0)))
 records=[]
 for l,r in [(0,195),(195,600),(600,825)]:
  seg=sorted([(a,b) for x,u,a,b in cuts if x<=l and r<=u])
  top=45;y=top+start
  for a,b in seg+[(1079,1079)]:
   assert top<a,(k,top,a)
   out.paste(im.crop((l,top,r,a)),(l,y))
   records.append([l,r,top,a,y-top])
   y+=a-top;top=b
  assert y==(1079-t if footer else 1049),(k,y)
 if footer:
  a,b,h=footer
  assert 0<=h<=8 and b-t-h<=1051
  # Leave the border and ornament alone. Restore exposed navy from beside the label.
  label=im.crop((102,a,351,b))
  out.paste(im.crop((365,a,614,b)),(102,a-t))
  out.paste(label,(102,a-t-h))
  assert out.crop((102,a-t-h,351,b-t-h)).tobytes()==label.tobytes()
  assert out.crop((0,472,825,1007)).tobytes()==im.crop((0,472,825,1007)).tobytes()
  assert 14<=start<=26 and a-t-h>=1028 and b-t-h-1<=1050
 return out,dict(shift=start,base=t,cuts=cuts,footer=footer,records=records)
def detect(f):
 im=Image.open(f);T=im.crop((0,58,825,118))
 def profile(l,r,fn):
  count=[sum(fn(T.getpixel((x,y)))for x in range(l,r)) for y in range(60)]
  spans=[(i+58,j+58) for i,j in runs([n>0 for n in count])if j-i>=5]
  return spans
 num=profile(117,151,lambda p:p[0]<119)
 pill=profile(195,226,lambda p:min(p)>148)
 gem=profile(717,732,lambda p:max(p)>110)
 title=profile(612,693,lambda p:max(p)>100)
 return (num,pill,gem,title)
def scan(task):
 folder,k,info,source=task
 orig=source/(k+'.png')
 a=Image.open(orig); b=Image.open(folder/(k+'.png'))
 assert a.size==b.size==(825,1125) and b.mode==a.mode=='RGB'
 assert sha(b.tobytes())==info['pixels'] and sha(a.tobytes())==info['source']
 if k.endswith('000'):
  assert a.tobytes()==b.tobytes()
  return []
 p=[]
 for l,r,u,v,dy in info['records']:
  # The series lettering is translated separately on the bottom navy strip.
  if info['footer']: v=min(v,info['footer'][0]-info['footer'][2])
  if u>=v:continue
  assert a.crop((l,u,r,v)).tobytes()==b.crop((l,u+dy,r,v+dy)).tobytes(),(k,u,v,dy)
 for l,r,u,v in info['cuts']:
  # Borders continue through these unlettered rows.
  ch=a.crop((max(100,l),u,min(729,r),v)).getchannel('R')
  if ch.getextrema()[0]<108:p.append([u,v,ch.getextrema()[0]])
 if info['footer']:
  u,v,t=info['footer'];y=u-t-info['base']
  assert a.crop((102,u,351,v)).tobytes()==b.crop((102,y,351,y+v-u)).tobytes()
  m=b.crop((105,1050,332,1061)).getchannel('R')
  if m.getextrema()[1]>90:p.append(['lower',m.getextrema()[1]])
  # Find the actual runs that cross the centre of the number, type, gem
  # and rarity. Separate these from the outside metal edge of each badge.
  spans=detect(folder/(k+'.png'))
  for j,regions in enumerate(spans):
   core=[(start,end)for start,end in regions if start<=95 and end>=90]
   if len(core)!=1 or core[0][0]<75 or core[0][1]>107:p.append(('label',j,regions))
  assert 0<=t<=8 and y>=1028
  assert b.crop((0,472,825,1007)).tobytes()==a.crop((0,472,825,1007)).tobytes()
 else: assert info['records'][0][2]+info['shift']==76 and info['records'][-1][3]+info['records'][-1][4]==1049
 return p
