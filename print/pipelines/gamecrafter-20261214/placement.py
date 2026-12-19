"""TGC candidate. Reclaim printed whitespace only, in whole rows. Never transform ink."""
from template import *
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
 if k[0]=='l':
  # Put even the entire outside edges of the original above and below the guides.
  off,gg=lot(im)
  a=[max([s for s in gg if lo<=s[0]<hi],key=lambda t:t[1]-t[0],default=(0,0)) for lo,hi in [(116,141),(190,221),(400,420),(460,502),(705,780),(1016,1036)]]
  a[4]=(max(a[4][0],a[4][1]-55),a[4][1])
  t=allocate(a,[7,6,8,8,8,6],61)
  return 31,0,[(0,825,*center(span,n))for span,n in zip(a,t) if n],None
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
def run(k):
 try:
  d=D/sys.argv[1]
  f=(D/sys.argv[2] if k[0]=='w' and k!='w000' else P/'frame')/(k+'.png')
  if f.parent==P/'frame':assert sha(f.read_bytes())==src[k]['frame']
  im=Image.open(f);assert im.size==(825,1125) and im.mode=='RGB'
  if k.endswith('000'):out,z=im.copy(),dict(original_back=True)
  else:out,z=render(k,im)
  z.update(source=sha(im.tobytes()),pixels=sha(out.tobytes()))
  w=d/f'{k}.png'
  out.save(w,dpi=(300,300),compress_level=3)
  with Image.open(w) as r:assert r.mode==out.mode and r.size==out.size and r.tobytes()==out.tobytes() and all(abs(v-300)<.02 for v in r.info['dpi'])
  return k,z
 except Exception as err:
  import traceback
  return k,traceback.format_exc().splitlines()[-3:]
if __name__=='__main__':
 out=D/sys.argv[1];out.mkdir()
 with ProcessPoolExecutor(max_workers=5) as pool: results=dict(pool.map(run,sorted(src)))
 bad={k:v for k,v in results.items()if not isinstance(v,dict)}
 (out/'position.json').write_text(json.dumps(results,sort_keys=True,indent=1))
 print(len(results),'checked',len(bad),'issues',list(bad.items())[:8])
 assert not bad
