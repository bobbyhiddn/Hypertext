"""Immutable input controls and source ink windows."""
from inputs import *
from frames import frame,rule,octagon,gem,LIGHT,CREAM,INK,GOLD,PALE,RIM
from lot import text_asset
from audit import trimbox
data=read(home/'source01/inventory.json')
require(data==read(home/'source02/inventory.json'))
for rel,hsh in data['pins'].items():
 require(digest(F/rel)==hsh,'input changed',rel)
@lru_cache(4)
def original(k):
 a=edition[k];z=data['entries'][k]
 require(a['source_sha256']==z['raw'] and a['print_sha256']==z['print'])
 im=master(k)
 old=cropprint(Image.open(R/a['print']).convert('RGB'))
 require(pixels(old)==z['trim'] and pixels(cropprint(print_fit(im)))==pixels(old))
 return im,old
def mask(im,level=140,light=False):
 return im.getchannel('R').point(lambda r:255 if (r>level if light else r<level) else 0)
def boxof(im,b,level=140,light=False):
 r=mask(im.crop(b),level,light).getbbox()
 require(r,'empty',b);return translate(r,*b[:2])
def gaps(a,b):
 return max(a[0]-b[2],b[0]-a[2],a[1]-b[3],b[1]-a[3])
def ensure_area(im,out,areas):
 diff=ImageChops.difference(im,out)
 require(diff.getbbox(),'unchanged face')
 for b in areas:diff.paste((0,0,0),tuple(b))
 require(diff.getbbox() is None,'changed outside',diff.getbbox())
def ensure_trim(old,trim,areas):
 require(trim.size==old.size==(750,1050))
 regions=[]
 for b in areas:
  a,t,r,d=trimbox(b)
  regions.append([a-4,t-4,r+4,d+4])
 ensure_area(old,trim,regions)
def move(im,out,b,dx,dy,role,text):
 # Exact rigid translation, including original colors and anti-aliased edges.
 r=translate(b,dx,dy);raw=im.crop(b)
 out.paste(raw,tuple(r[:2]))
 return dict(role=role,text=text,src=list(b),dst=r,scale=1,ink=pixels(raw),rigid=True)
def rigid(im,out,roles):
 for rec in roles:
  if rec.get('rigid'):
   require(pixels(im.crop(rec['src']))==rec['ink']==pixels(out.crop(rec['dst'])),rec['role'],'moved part changed')
def guard_records(roles):
 for i,q in enumerate(roles):
  for p in roles[:i]:
   a,b=p['dst'],q['dst']
   require(gaps(a,b)>=0,'intersects',q['role'],p['role'],b,a)
def spacer(im,f,level,light):
 # Check measured plates at their actual threshold before lifting an entire word.
 a,t,r,b=f
 box=boxof(im,(a-2,t-2,r+2,b+2),level,light)
 require(max(abs(q-p) for p,q in zip(box,f))<=1,'edge',f,box)
 return box
