"""Fit the registered text within the fixed frame. Reserve original whitespace before justification."""
from plans import options, floor
def inset(k,areas,wide=False):
 a,o,n,l,r=[areas[j] for j in range(5)]
 ua=floor(k,'ability');un=floor(k,'NT and notes');v=floor(k,'verses')
 def spare(j,box):
  ops=options(k,j,box)
  return box[3]-box[1]-ops[0][0] if ops else -999
 def reduce(b,top=0,bottom=0,left=0,right=0):
  x,y,u,d,mode=b
  return (x+left,y+top,u-right,d-bottom,mode)
 ab=spare(0,a);nt=min(spare(3,l),spare(4,r))
 assert min(ab,nt)>=0,(k,ab,nt)
 dx=max(0,v-(n[0]-o[2])) if wide else 0
 best=None
 for extra in range(dx+1):
  left=reduce(o,right=extra);right=reduce(n,left=dx-extra)
  yo=spare(1,left);yn=spare(2,right)
  if min(yo,yn)<0:continue
  for up in range(min(ab,max(0,ua-o[1]+a[3]))+1):
   t=max(0,ua-o[1]+a[3]-up)
   if t>min(yo,yn):continue
   low=max(0,un-l[1]+n[3])
   # Spend most surplus on space inside each block. Give the references
   # and the ability a share of the breathing room around the dividers.
   dn=max(0,low-(yn-t),min(nt//4,low//3))
   if dn>nt:continue
   bottom=max(0,low-dn)
   score=sum((p/(1+total))**2 for p,total in [(up,ab),(dn,nt),(t,yo),(t+bottom,yn)])
   score+=.0005*(2*extra-dx)**2 + .0002*(max(0,yo-yn-30))**2
   score+=.0008*(up*2-t)**2
   if best is None or score<best[0]:
    best=(score,dict(enumerate([reduce(a,bottom=up),reduce(left,top=t),reduce(right,top=t,bottom=bottom),reduce(l,top=dn),reduce(r,top=dn)])))
 assert best,(k,ab,nt,ua,un,dx)
 return best[1]
