"""Search 4-line wording at constant spacing *within each line*, preserving type."""
from envelope import *
from itertools import product
def four(k,n,limit,verbose=False):
 m=prior16[k];t=m['tokens'];N=len(t)
 blocks,r,g=safeguards(k);line,_=profiles(blocks)
 f=1+n/100
 @cache
 def step(i,j,l,a,b):
  w,_,lo,_,A=line(i,j,a)
  v,hi,_,B,_=line(j,l,b)
  dx=(w-v)//2+4
  if dx<0:A={y:bits<<(-dx) for y,bits in A.items()};dx=0
  B={y:((bits|(bits<<1)) if (w-v)%2 else bits)<<dx for y,bits in B.items()}
  for dist in range(lo-hi,0,-1):
   if any(A.get(y+dist-1,0)&bits for y,bits in B.items() if y+dist<=lo):return dist
  raise ValueError((i,j,l,a,b))
 def allowed(i):
  return i==N or (t[i-1] not in ('or','COMPLEXITY','LORE','CONTEXT') and t[i]!='or')
 def viable(j):return not (j<N and t[j-1] in ('the','an','a','of','from','your','that',"player's","card's",'and','to','in','then','That','one','If','two','those','has'))
 widths=[x[0] for x in blocks]
 @cache
 def spacing(i,j):
  return [(gap,line(i,j,gap)[0]) for gap in (6,7,8,9,10,5) if 420<=f*(sum(widths[i:j])+(j-i-1)*gap)<=871]
 head=height(topbox(source(k)));best={};ct=0
 for h,j,l in combinations(range(1,N),3):
  if not all(allowed(x) for x in (h,j,l)):continue
  bounds=[0,h,j,l,N]
  seq=list(pairwise(bounds))
  choices=[spacing(*x) for x in seq]
  if not all(choices):continue
  phrasing=sum(not viable(i) for i in (h,j,l))
  phrase_bonus=sum(t[i-1][-1] in '.;,' for i in (h,j,l))
  for a,b,c,d in product(*choices):
   gaps,w=zip(a,b,c,d)
   if max(gaps)-min(gaps)>2:continue
   ct+=1
   raw=[step(*bounds[i:i+3],*gaps[i:i+2]) for i in range(3)]
   hops=[round(max(max(raw)*f-2,s*f)+4,2) for s in raw]
   heights=[line(i,j,gap)[1:3] for (i,j),gap in zip(seq,gaps)]
   total=round((head-heights[0][0]+heights[-1][1])*f+sum(hops)+11,3)
   demand=math.ceil(total-115)
   loss=sum((x-sum(w)/4)**2 for x in w)/4+sum((8-gap)**2*850 for gap in gaps)
   loss+=phrasing*29000-phrase_bonus*8000
   key=(max(0,demand-limit),loss+max(0,demand+4-limit)*1500)
   for tab in ['any']+(['preferred'] if not phrasing else []):
    if tab in best and best[tab][0]<=key:continue
    best[tab]=(key,dict(ends=bounds[1:],text=[' '.join(t[i:j]) for i,j in seq],widths=[round(x*f,3) for x in w],
        heading_h=head,gaps=gaps,steps=hops,extents=[[-a,b] for a,b in heights],height=total,
        need=demand,spare=limit-demand,available=limit,opposed=raw))
 if verbose:print(k,n,ct,best)
 answer=best['any'][1]
 answer['choices']=ct
 return answer
if __name__=='__main__':
 for k in ['w006','w023']:
  for n in [15,20]:
   four(k,n,59 if k=='w006' else 63,True)
