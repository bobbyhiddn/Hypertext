from budgets03 import *
from functools import lru_cache
@lru_cache(maxsize=None)
def opt(n,j,sw,cw,space,tail,titlepad=1):
 r=S[n]
 dots,g=r['D'][j];gap=r['gaps'][j*2]+titlepad
 def row(i,b):
  tot=0;up=dn=0
  for p in range(i,b):
   w,h,base,sp=dots[p]
   if i!=p:tot+=max(gap,15) if p==1 else min(sp,space)
   tot+=w
   if p<2:base=h
   up=max(up,base);dn=max(dn,h-base)
  return tot,up+dn
 @cache
 def dp(i,rem):
  if i==0:return 0,0,[]
  opts=[]
  width=cw if rem else sw
  for pos in range(i-1,-1,-1):
   if pos==1:continue
   x,h=row(pos,i)
   if x>width:break
   t=dp(pos,max(rem-1,0))
   if t:
    opts.append((t[0]+h+((gap if len(t[2])==1 else g) if pos>0 else 0),t[1]+(width-x)**2,t[2]+[(i,x,h)]))
  return min(opts)if opts else None
 return dp(len(dots),tail)
def bounds(sw,cw,space,tail):
 ranks=[]
 for i,r in enumerate(S):
  a=opt(i,0,sw,cw,space,0)
  b=opt(i,1,sw,cw,space,tail)
  if not a or not b:ranks.append((999,r['name']));continue
  ranks.append((650+a[0]+b[0]+r['gaps'][1]+1,r['name']))
 return sorted(ranks,reverse=True)
if __name__=='__main__':
 for sw,cw in ((518,420),(520,426),(525,428),(530,430),(540,430),(544,430)):
  for tail in (1,2,3):
   print(sw,tail,bounds(sw,cw,6,tail)[:4])
 for n in (5,13,24,56):
  print(S[n]['name'],opt(n,0,520,425,6,0),opt(n,1,520,425,6,2))
