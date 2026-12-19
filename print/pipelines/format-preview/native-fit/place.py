"""Generate constraint plans in native units. No flattened face is emitted."""
from flow import *
def slack(k,im):
 # Formerly unused space inside the two side-by-side language fields is eligible
 # only where BOTH columns are clear. Preserve both rails and the center divider.
 cuts=[]
 for tag,x,X,y,Y,pad in [('art-stat',75,960,522,544,8),('stat-pip',75,960,565,580,5),
   ('pip-rule',75,960,623,645,8),('OT',74,964,813,902,6),('NT',74,964,944,1034,6),
   ('languages',73,962,1078,1236,6),('trivia',74,962,1279,1301,7),('trivia-base',86,951,1424,1455,7)]:
  cols=[(x,X)] if tag!='languages' else [(92,492),(545,942)]
  ys=[dark(im.crop((l,y,r,Y)),141).getprojection()[1] for l,r in cols]
  for a,b in spans([not any(r) for r in zip(*ys)]):
   if b-a>pad and not(tag=='languages' and b+y<=1090 and a+y>=1086):
    cuts.append([tag,y+a,y+b,b-a-pad,cols])
 return cuts
def reclaim(cuts,n):
 result=[]; counts=[0]*len(cuts)
 for _ in range(n):
  i=min((j for j,c in enumerate(cuts) if counts[j]<c[3]),key=lambda j:(counts[j]+1)/cuts[j][3])
  counts[i]+=1
 for (tag,a,b,m,cols),u in zip(cuts,counts):
  if u:
   start=(a+b-u)//2;result.append([tag,start,start+u,cols])
 return result
def blocks(data,pts,min_gap=6):
 # A legal break must be a continuous blank between runs on the same source line.
 out=[]
 for j,(line,inkpts) in enumerate(zip(data['rows'],pts)):
  a,t,r,b=line['box']
  intervals=[a]+[(l+r)//2 for l,r in line['gaps'] if r-l>=min_gap]+[r]
  spans_=[[] for _ in intervals]
  from bisect import bisect_right
  for x,y in inkpts:spans_[bisect_right(intervals,x)-1].append((x,y))
  for s in spans_[:-1]:
   l,t,r,b=boxof(s)
   out.append((j,l,t,r,b,line['base']))
 return out
def arrange(pieces,f):
 # Preserve every gap within a line. Join former source lines with a real space.
 # Choose minimal line count, then balance. Test bounding heights of the actual words in each new line.
 @lru_cache(None)
 def choices(i):
  runs=[];out=[]
  for j in range(i,len(pieces)):
   ix,l,t,r,b,baseline=pieces[j]
   if not runs or runs[-1][0]!=ix:runs.append([ix,l,t,r,b,baseline])
   else:
    prev=runs[-1];prev[3]=r;prev[2]=min(prev[2],t);prev[4]=max(prev[4],b)
   w=sum(u[3]-u[1] for u in runs)+8*(len(runs)-1)
   if w*f>878:break
   up=max(u[5]-u[2] for u in runs)
   dn=max(u[4]-u[5] for u in runs)
   out.append((j+1,w,up,dn,[q[:] for q in runs]))
  return out
 @lru_cache(None)
 def path(i,strict):
  if i==len(pieces):return (0,0,0,[])
  best=None
  for j,w,up,dn,runs in choices(i):
   if w*f<215 and j!=len(pieces):continue
   rest=path(j,strict)
   if rest is None:continue
   n,h,c,trail=rest
   v=(n+1,h+up+dn,c+(878-w*f)**2+(500000 if w*f<230 else 0),[(w,up,dn,runs)]+trail)
   score=lambda v:(v[0],v[1]+v[2]/(120000 if strict else 11000),v[2])
   if best is None or score(v)<score(best):best=v
  return best
 return path(0,False),path(0,True)
def fit(k,im,data,pts,n,*,policy=None,min_gap=6):
 f=1+n/100
 cuts=slack(k,im) if policy is None else policy
 budget=sum(v[3] for v in cuts)
 result=dict(space=budget,old=old[k][str(n)]['reason'] or 'clear')
 if data['cross']:return dict(result,reason='joined',junctions=data['cross'])
 if data['edge']:return dict(result,reason='edge',junctions=data['edge'])
 pieces=blocks(data,pts,min_gap)
 head=ink(im,[415,654 if k!='w076' else 652,610,685 if k!='w076' else 682],145)
 top=654-(2 if k=='w076' else 0);bottom=769-(2 if k=='w076' else 0)
 for solution in arrange(pieces,f):
  if not solution:return dict(result,reason='break')
  num,H,loss,lines=solution
  # Four units between rows, five below heading, three above and below.
  total=(H+height(head))*f+4*(num-1)+11
  demand=max(0,ceil(total-(bottom-top)))
  if demand<=budget:break
 if demand>budget:return dict(result,reason='height',need=demand,short=demand-budget,rows=num)
 gaps=reclaim(cuts,demand)
 T=top-sum(b-a for _,a,b,c in gaps if a<top)
 B=bottom+sum(b-a for _,a,b,c in gaps if a>bottom)
 Y=T+3+(B-T-total)/2
 Y0=Y;Y+=height(head)*f+5
 dest=[]; widths=[]
 for w,up,dn,runs in lines:
  X=518-w*f/2;widths.append(w*f)
  for row,l,t,r,b,base in runs:
   dest.append([row,l,t,r,b,X,Y+(up+t-base)*f])
   X+=(r-l+8)*f
  Y+=(up+dn)*f+4
 assert Y-4<=B-3+1e-5
 return dict(result,reason='geometry',need=demand,rows=num,widths=widths,hero=head,heading_y=Y0,dest=dest,cuts=gaps,area=[T,B])
if __name__=='__main__':
 plan={};c=Counter()
 for k in stats:
  im=get(k,True);data,points,g=read_lines(k,im)
  plan[k]={str(n):fit(k,im,data,points,n) for n in (15,20)}
  for n,p in plan[k].items():
   c[(n,p['reason'])]+=1
   if p['reason'] not in ('geometry','joined'):print(k,n,p)
 (D/'word-plan.json').write_text(json.dumps(plan,indent=1))
 print(c)

