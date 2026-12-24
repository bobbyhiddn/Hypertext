import sys,traceback,collections,json
from pathlib import Path
W=Path(__file__).resolve().parent
sys.path.insert(0,str(W.parent/'workbench-04'))
import source
source.K[:]=['w%03d'%n for n in range(1,91)]
import ink04 as b
fail=collections.defaultdict(list)
for k in b.K:
 try:
  m=b.make(1,k);r,e=b.check(m)
  if e:fail[str(e[:2])].append(k)
 except Exception as e:fail[str(e)].append(k)
print(len(b.K),'checked',dict(fail))
for j in range(5):
 needs=[]
 for k in b.K:
  box=b.layout(1,k)[0][j]
  try:ops=b.options(k,j,box);h=ops[0][0] if ops else 10000
  except: h=10001
  needs.append((h,k))
 print(j,sorted(needs,reverse=True)[:10])
