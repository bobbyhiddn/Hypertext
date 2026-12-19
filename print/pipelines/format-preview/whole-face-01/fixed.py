"""Re-budget intact placements while keeping the stats row registered exactly."""
import sys
from pathlib import Path
parent=Path(__file__).resolve().parent
sys.path.insert(0,str(parent.parent/'contours'))
from verify3 import *
from functools import lru_cache
import copy
def space(k,im,strict=True):
 b,p,e=budget(k,im)
 b=[c for c in b if c[1]>=623]
 if not strict:
  # New trial. Minimum clear native lattice rows by region. Any slope or
  # edge under dispute is excluded by clearance(), never cut a divider.
  b=[]
  def seats(tag,y,Y,pad,cols):
   rows=[dark(im.crop((x,y,X,Y)),141).getprojection()[1] for x,X in cols]
   return [[tag,y+a,y+z,z-a-pad,cols] for a,z in spans([not any(r) for r in zip(*rows)]) if z-a>pad]
  for t,y,Y,pad,x,X in [('pip-rule',623,645,6,75,960),
                         ('OT',813,902,4,74,964),('NT',944,1034,4,74,964),
                         ('trivia',1279,1301,5,74,962),('trivia-base',1424,1455,6,86,951)]:
   b.extend(seats(t,y,Y,pad,[(x,X)]))
  p=[seats('languages',1078,1236,4,[col]) for col in [(92,492),(545,942)]]
  e=min(sum(c[3] for c in a) for a in p)
 options=b+([['pair',1090,1090+e,e,[]]] if e else [])
 cap=sum(v[3] for v in options)
 def allocate(need):
  simple=reclaim(options,need)
  cnt=sum(z-a for tag,a,z,c in simple if tag=='pair')
  ops=[item for item in simple if item[0]!='pair']
  for col in p:ops+=reclaim(col,cnt)
  clearance(im,ops,need)
  return ops,cnt
 return cap,allocate
def clearance(im,ops,need):
 used=[set(),set()]
 for tag,a,z,cols in ops:
  assert a>=623 and tag not in ('art-stat','stat-pip') and z>a
  for l,r in cols:assert im.crop((l,a,r,z)).convert('L').getextrema()[0]>=141
  for x in range(71,965):
   if tag=='languages' and (497<=x<=539 or (x<497)!=(cols[0][0]<497)):continue
   if any(l<=x<r for l,r in cols):continue
   for y in range(a,z):
    red,g,blue=im.getpixel((x,y))
    assert red>=94 or red-blue>=60,(tag,x,y)
  for i in range(2):
   if tag=='languages' and (cols[0][0]<497)!=(i==0):continue
   for y in range(a,z):assert y not in used[i];used[i].add(y)
 assert list(map(len,used))==[need,need]
if __name__=='__main__':
 for k in plans:
  im=get(k,True);a=space(k,im)[0];b=space(k,im,False)[0]
  needs=[]
  for n in ('15','20'):
   cur=new.get(k,{}).get(n) or plans[k][n]
   needs.append(cur.get('need',0))
  if max(needs)>a or not max(needs):print(k,*needs,'fixed',a,'finer',b)
