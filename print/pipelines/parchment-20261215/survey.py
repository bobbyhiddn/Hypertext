from pathlib import Path
import sys,json
D=Path(__file__).resolve().parent;P=D.parent
sys.path.insert(0,str(P/'gamecrafter-20261214'))
import lines as b
import source
q=b.q
from concurrent.futures import ProcessPoolExecutor
keys=['w%03d'%i for i in range(1,91)]
def survey(k):
 z,g,p,w=b.DATA[k]=source.load(k)
 # left panel. Native heights with tradeoff of breaks
 def req(j,x):
  a=b.choices(k,j,x,'head')
  return min([e[0]for e in a]or[9999])
 body=[req(0,x)for x in [374,390,404]]
 verses=[req(1,x)+req(2,x)+max(16,b.floor(k,'verses')) for x in [438,450,468]]
 A,B,H=q.language(k,q.v.master(k))
 n=[[q.v.width(r)for r in side]for side in (A,B)]
 height=[[q.v.ht(r)for r in side]for side in (A,B)]
 floors={t:b.floor(k,t)for u,t,a,v in z['spacing']if u=='native'and not t.startswith('note')}
 return k,z['card']['WORD'],body,verses,n,height,floors
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4)as pool:data=list(pool.map(survey,keys))
 (D/'measures.json').write_text(json.dumps(data))
 for i,j in [(2,0),(2,1),(3,0),(3,1)]:
  print(i,j,'hardest',[(r[0],r[1],r[i]) for r in sorted(data,key=lambda r:-r[i][j])[:8]])
 for r in data:
  if r[0]in ['w003','w004','w021','w090','w015','w065']or any(max(g)>226 for g in r[4]):print(*r)
 print('largest gaps',{i:max(r[6].get(i,0) for r in data) for i in data[0][6]})
