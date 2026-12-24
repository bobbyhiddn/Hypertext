"""Search only isolated, whole R and E masks with fixed aspect and original colors."""
from calibrate5 import *
def inventory5():
 for k in sorted(simple+more+joins):
  if not any(t in wordcopy(k)['ABILITY_TEXT'].split() for t in ['Reveal','Return','Each','Exchange','VERB,','LORE','CONTEXT']):continue
  for j,s,cl in ranges5(k):
   ids=[]
   if s in ('Reveal','Return','Each','Exchange'):ids=[(s[0],0)]
   if s=='VERB,' and len(cl)==4:ids=[('R',1)]
   if s=='LORE' and len(cl)==4:ids=[('R',2),('E',3)]
   if s=='CONTEXT' and k=='w014':ids=[('E',3)]
   for g,idx in ids:
    yield g,(k,j,s,idx),phrase(cl,[(idx,0,0)])
def score5():
 target,top=reference5();A=defaultdict(list)
 for g,source,tile in inventory5():
  l,t,r,b=tile['b'];ref=(330 if g=='R' else 350)
  for ratio in sorted(set([1]+[z/(b-t) for z in (22,22.5,23,23.5,24)])):
   if abs(ratio-1)>.10:continue
   for i in range(-5,6):
    for j in range(-2,3):
     x=ref+i/2;y=728.5-(b-t)*ratio/2+j/2
     bb,q,f=uniform5(tile,x,y,ratio)
     if bb[0]<329 or bb[2]>368 or bb[1]<716 or bb[3]>741:continue
     p=set(q)
     n=len(target&p)
     if n<.80*len(p):continue
     A[g].append((2*n-len(p),source,ratio,x,y,bb,p))
 def best5(case):
  z={}
  def eligible(g):
   return sorted([a for a in A[g] if case(a)],key=lambda a:-a[0])[:240]
  for a in eligible('R'):
   for b in eligible('E'):
    if a[-1]&b[-1]:continue
    mapped=a[-1]|b[-1]|top;hits=len(mapped&target)
    overlap=2*hits/(len(mapped)+len(target));coverage=hits/len(target)
    p=(min(coverage,overlap),coverage,overlap,a[:-1],b[:-1])
    desc=(a[1][0],b[1][0])
    if desc not in z or p>z[desc]:z[desc]=p
  return sorted(z.values(),reverse=True)[:5]
 for group in [lambda a:a[2]==1,lambda a:a[1][0]=='w020',lambda a:True]:
  for q in best5(group):print(tuple(round(n,4) for n in q[:3]),q[3:])
if __name__=='__main__':score5()
