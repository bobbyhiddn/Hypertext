"""White intervals associated with the text, never through the curved ends of a rail.
Sizes in 1024 × 1536 coordinates. A vanishing gap does not count as usable.
"""
from common import *
from margin_scan import lettering

def zones(k,im):
 # Widths are deliberately broader than the adjoining piece of text. A full rule
 # is translated as one piece with both corners. No part is sampled as text.
 assert k in ('w006','w023','w013','w057')
 out=[]
 for name,x,X,a,b,pad in [('OT heading',426,611,780,797,4),('NT heading',427,612,912,929,3),
     ('OT lower',86,950,881,901,4),('NT lower',86,950,1017,1033,4),('before footer',75,962,1436,1458,6)]:
  gaps=[(l+a,r+a) for l,r in spans([not v for v in dark(im.crop((x,a,X,b)),141).getprojection()[1]])]
  if not gaps:continue
  l,r=max(gaps,key=lambda q:q[1]-q[0])
  capacity=r-l-pad
  if capacity<=0:continue
  if name.endswith('heading'):
   box=bb([xy for p in lettering(im,81,l,954,r+26) for xy in p])
   assert box[0]>=x+4 and box[2]<=X-4 and box[1]>=r,(k,name,box)
  elif name.endswith('lower'):
   assert r==b
   # Test the entire final line against the side curls. In both of these cards
   # letters off the straight section are in the first line only.
   pts=[xy for p in lettering(im,71,a-18,964,b+1) for xy in p if xy[1]>a-7]
   assert all(x+4<=i<X-4 for i,j in pts) and max(j for i,j in pts)<l,(k,name,bb(pts))
  elif name=='before footer':
   assert r==b
   assert im.crop((70,l,967,r)).getchannel('R').getextrema()[0]>=141
  out.append([name,l,r,capacity,[(x,X)]])
 return out

def reserve_extra(k,im):
 lim,take=space(k,im,False)
 old,paired=take(lim)
 z=zones(k,im)
 repl={name for name,*other in z}
 def keep(op):
  t,a,b,c=op
  if 'before footer' in repl and t=='trivia-base' and b>=1436:return False
  if 'NT lower' in repl and t=='NT' and b>=1017:return False
  if 'OT lower' in repl and t=='OT' and b>=881:return False
  return True
 main=[[t,a,b,b-a,c] for t,a,b,c in old if t!='languages' and keep([t,a,b,c])]
 langs=[op for op in old if op[0]=='languages']
 full=main+z
 cap=sum(op[3] for op in full)+paired
 def get_cuts(need):
  assert paired<=need<=cap
  ops=reclaim(full,need-paired)+langs
  for side in [0,1]:
   placed=set()
   for name,a,b,col in ops:
    if name=='languages' and (col[0][0]<497)!= (side==0):continue
    assert a>=625 and b>a and b<=1458
    assert not placed.intersection(range(a,b))
    placed.update(range(a,b))
    for x,X in col:assert im.crop((x,a,X,b)).convert('L').getextrema()[0]>=141
   assert len(placed)==need
  return sorted(ops,key=lambda z:z[1])
 return cap,get_cuts,z
if __name__=='__main__':
 for k in ('w006','w023','w013','w057'):
  im=source(k);cap,take,z=reserve_extra(k,im)
  print(k,cap,z,take(cap))
