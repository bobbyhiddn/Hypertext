"""Extract an ordered atlas made of the already separated original ink at proof scale."""
from pathlib import Path
import json,sys,hashlib,io
from PIL import Image
D=Path(__file__).resolve().parent
P=D.parent/'print-prep-03'
sys.path.insert(0,str(P))
import right03 as q
K=['w003','w004','w020','w023']
sha=lambda x:hashlib.sha256(x).hexdigest()
def load(k):
 z=json.loads((P/f'run01/checks/{k}.json').read_text())
 words=[a for line in z['ability'] for a in line]
 hd,ts,_=q.atoms(k)
 assert ' '.join(a['word'] for a in words[1:])==z['card']['ABILITY_TEXT']
 assert all(t['scale']==1.2 for t in words) and all(t['scale']==1 for t in z['fields'])
 assert len(ts)==len(words)-1
 pieces=[];groups=[];rows=[]
 def add(src,offset=0):
  l,t,r,b=src
  assert 52<=l<r<=981 and 635<=t<b<=1233
  pieces.append([l-52,t-635,r-l,b-t])
  rows.append([len(pieces)-1,r-l,b-t,int(round(offset))])
  return rows[-1]
 groups.append([add(t['placed'],round(t['xy'][1]+1.2*(u['base']-u['b'][1]))-t['placed'][1])for t,u in zip(words,[hd]+ts,strict=True)])
 for i in [1,3]:
  a,b,s,_=q.verse_parts(k,i)
  vv=[f for f in z['fields'] if f['group'] in (i-1,i)]
  groups.append([add(f['dst'],u['base']-u['b'][1] if u else 0) for f,u in zip(vv,[None,None]+list(b),strict=True)])
 for i in [4,5]:groups.append([add(f['dst'])for f in z['fields'] if f['group']==i])
 assert len(z['card']['TRIVIA_BULLETS'])==3
 return z,groups,pieces,[a['word']for a in words]
if __name__=='__main__':
 for k in K:
  z,g,p,words=load(k)
  print(k,[(len(gr),sum(t[1]for t in gr),max(t[2] for t in gr),max(t[1] for t in gr)) for gr in g])
  print('heights',[(sum(r[2]for r in col),max(t[1]for t in col),sum(t[1]for t in col[3:]))for col in g[3:]])
  print('body',g[0][:4],words[:4])
