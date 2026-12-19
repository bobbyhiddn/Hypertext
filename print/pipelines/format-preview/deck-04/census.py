"""Account for intact ability runs. No break or content inferred from width alone."""
from pathlib import Path
import sys,json,hashlib
root=Path(__file__).resolve().parent
previous=root.parent/'deck-03'
sys.path.insert(0,str(previous))
from mapping import *
root=Path(__file__).resolve().parent  # Keep output local even after imported settings.
def inspect_one(k):
 seq=sites(k)
 words0=wordcopy(k)['ABILITY_TEXT'].split()
 a=dict(source=edition[k]['source_sha256'],recipe=edition[k]['recipe'],name=edition[k]['label'],registered=len(seq),words=len(words0))
 if k in disputed:
  require(disputed[k]['tokens']==words0)
  a.update(status='contact',registered_sites=seq,review=rows[k]['cross'])
  return a
 cc,h=scan(k)
 require(not any(sum(t<=v<b for v in rows[k]['centers'])>1 for (l,t,r,b),q,f in cc),k,'cross')
 pts,lookup=assign(k,cc,set())
 require(set(lookup)==set(range(len(cc))) and set(pts)==set(range(len(seq))),k,'coverage')
 runs=[]
 for j,(line,c,bl,l,r) in enumerate(seq):
  unit=phrase(cc,pts[j]);x,y,u,b=unit['b']
  require(abs(x-l)<=2 and abs(u-r)<=2 and y<=c+2 and c<b+2 and b-y<=45,k,'alignment',j,unit['b'],l,r)
  columns=sorted({px for nr,_,_ in pts[j] for px,py in cc[nr][1]})
  inner=[[p+1,q] for p,q in pairwise(columns) if q-p-1>=2]
  runs.append(dict(line=line,base=bl,bounds=unit['b'],cores=len(pts[j]),ink=hashlib.sha256(unit['tile'].tobytes()).hexdigest(),internal_blank_columns=inner))
 require(sum(t['cores'] for t in runs)==len(cc))
 a.update(status='phrase mapping needed',runs=runs,heading=hashlib.sha256(h['tile'].tobytes()).hexdigest())
 if len(words0)==len(seq):
  _,tiles,don=extract(k)
  require(not don and [z['token'] for z in tiles]==words0)
  require([z['ink'] for z in runs]==[hashlib.sha256(t['tile'].tobytes()).hexdigest() for t in tiles])
  a['status']='one run per token'
 return a
def build():
 require(all(digest(F/n)==v for n,v in read(previous/'manifest.json').items()),'frozen inputs changed')
 pending=set(words)-{'w003','w004','w008','w013','w023'}
 require(len(pending)==85)
 records={}
 for k in sorted(pending):
  try:records[k]=inspect_one(k)
  except (ValueError,AssertionError) as e:records[k]=dict(status='hold',reason=str(e))
 print(Counter(z['status'] for z in records.values()),[k for k,m in records.items() if m['status']=='hold'])
 return records
if __name__=='__main__':
 a=build();b=build();require(a==b)
 write(root/'remaining.json',a)
 print(digest(root/'remaining.json')[:16])
