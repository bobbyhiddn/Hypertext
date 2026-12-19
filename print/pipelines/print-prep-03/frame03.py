"""One immutable outline. The wider place on the spine is shared by every ability."""
from measure03 import *
from ink import plot
TOP,BOTTOM,LEFT,RIGHT=650,1222,80,960
AXIS,TAB,SHOULDER,HEEL,CROSS=418,520,909,1030,984
LEFT_EDGE=AXIS-20
PANE=AXIS+20
TURN=TAB+20
LEARN=TAB+11
Y0,Y1=SHOULDER+11,HEEL-10
QA,QB=SHOULDER-11,CROSS-11
NOTES,GLYPHS=CROSS+11,HEEL+9
HEADER=652
THRESH=20
CONTOUR=((AXIS,641),(AXIS,SHOULDER),(TAB,SHOULDER),(TAB,HEEL),(AXIS,HEEL),(AXIS,1232))
def footprint(rr):
 p=deck5.profile5(rr,20)
 return min(p),min(a for a,b in p.values()),max(p)+1,max(b for a,b in p.values())
def playplan(k):
 hd,ts,rep=atoms(k);n=len(ts)
 head=c.line([hd],(LEFT+LEFT_EDGE-c.stretch([hd],S,0))/2,0,0,S)
 bx=footprint(head);hy=HEADER-bx[1];start=hy+bx[3]+18
 breaks=[i+1 for i,q in enumerate(ts) if q['token'].endswith(('.','!','?'))]
 options={}
 for i in range(n):
  if i and not allowed(ts,i):continue
  options[i]=[]
  for j in range(i+1,n+1):
   if j-1>i and j-1 in breaks:break
   if not allowed(ts,j):continue
   words=ts[i:j]
   if c.stretch(words,S,5)>TAB-20-LEFT:break
   for wide,right in [(False,LEFT_EDGE),(True,TAB-20)]:
    if wide and c.stretch(words,S,10)<LEFT_EDGE-LEFT-2:continue
    sp=min(10,int((right-LEFT-1.8-c.stretch(words,S,0))/max(1,j-i-1)))
    if sp<5:continue
    row=c.line(words,LEFT+1,0,sp,S);l,t,r,b=footprint(row)
    if l<LEFT or r>right:continue
    if wide and r<=LEFT_EDGE:continue
    # Confirm all inter-token gaps on the actual ink, including resampling.
    boxes=[footprint([q]) for q in row]
    if any(a[2]+4>z[0] for a,z in pairwise(boxes)):continue
    tag=words[-1]['token']
    cost=950+(right-r)**2*.021+(10-sp)**2*16
    if j<n and tag in ('a','an','the','each','that','If','from','of','to','your','one','chosen','other','those','any'):cost+=510
    if j<n and tag+' '+ts[j]['token'] in ('card type','Chapter Lot','one Letter','your hand','two cards','each other','those cards'):cost+=600
    if j==n and j-i==1:cost+=1700
    if wide:cost+=1900
    options[i].append((j,wide,row,sp,(l,t,r,b),cost))
 # Pareto frontier, preserving the least-cost paths as well as earliest endings.
 def solve(gap,par):
  states=[{} for i in range(n+1)]
  states[0][start]=(0,[])
  for i in range(n):
   if not states[i]:continue
   best=float('inf')
   for y,(value,seq)in sorted(states[i].items()):
    if value>=best:continue
    best=value
    for z in options[i]:
     j,wide,row,sp,(l,t,r,b),cost=z
     y0=max(y,Y0 if wide else 0)
     y1=y0+b-t
     if y1>(Y1 if wide else BOTTOM-3):continue
     after=y1+gap+(par if j in breaks else 0)
     score=value+cost+(max(0,y0-y-80)**2)*.30
     if after not in states[j] or states[j][after][0]>score:states[j][after]=(score,seq+[z])
  if states[n]:return min(states[n].values(),key=lambda t:t[0])
 for gap,par in [(8,12),(7,10),(6,8),(5,7),(4,6)]:
  result=solve(gap,par)
  if result:break
 ok(result is not None,k,'body envelope',start)
 cost,plan=result
 # Fit line tops to a uniform rhythm. Clamp to both forward and backward limits.
 lows=[];highs=[];hh=[];steps=[]
 for j,wide,row,sp,(l,t,r,b),cost in plan:
  hh.append(b-t);steps.append(b-t+gap+(par if j in breaks else 0))
  lows.append(max(start if not lows else lows[-1]+steps[-2],Y0 if wide else 0))
  highs.append((Y1 if wide else BOTTOM-3)-(b-t))
 for i in range(len(plan)-2,-1,-1):highs[i]=min(highs[i],highs[i+1]-steps[i])
 def locate(ln,y):return [(a,x,round(y+v,4))for a,x,v in ln]
 layout=[locate(head,hy)];ends=[];spaces=[];anchors=[]
 spare=BOTTOM-3-start-sum(steps[:-1])-hh[-1];m=len(plan)
 rise=min(21,spare/max(1,m-1));target=start+.45*(spare-rise*(m-1))
 for i,(j,wide,row,sp,(l,t,r,b),cost)in enumerate(plan):
  lower=max(lows[i],anchors[-1]+steps[i-1]if i else start)
  ok(lower<=highs[i],k,i)
  anchor=max(lower,min(highs[i],round(target)))
  anchors.append(anchor);layout.append(locate(row,anchor-t));ends.append(j);spaces.append(sp)
  target+=steps[i]+rise
 # Aim for a consistent rhythm, with spare room at the ends of short blocks.
 # Project forwards and backwards, retaining the limits of each line.
 for _ in range(16):
  for i in range(len(plan)-2,-1,-1):
   anchors[i]=max(lows[i],min(highs[i],anchors[i],anchors[i+1]-steps[i]))
  for i in range(1,len(plan)):
   lo=max(lows[i],anchors[i-1]+steps[i-1])
   anchors[i]=min(highs[i],max(lo,min(anchors[i],anchors[i-1]+steps[i-1]+19)))
  for i in range(len(plan)-2,-1,-1):
   anchors[i]=min(highs[i],max(lows[i],anchors[i],anchors[i+1]-steps[i]-19))
  for i in range(1,len(plan)-1):
   lo=max(lows[i],anchors[i-1]+steps[i-1]);hi=min(highs[i],anchors[i+1]-steps[i])
   a=anchors[i-1]+steps[i-1];b=anchors[i+1]-steps[i]
   anchors[i]=min(hi,max(lo,round((a+b)/2)))
 for i,z in enumerate(plan):layout[i+1]=locate(z[2],anchors[i]-z[4][1])
 rec,gaps,marks=c.draw(v.master(k).copy(),layout,20)
 safe_breaks(rec)
 ok(min(gaps)>=4 and marks[-1][3]<=BOTTOM-3,k,'play gaps',gaps)
 ok(all(q in ends for q in breaks),k,'sentence')
 ok(all(l>=LEFT and r<=(TAB-20 if t>=Y0 and b<=Y1 else LEFT_EDGE) for l,t,r,b in marks),k,'plate')
 return layout,rec,dict(space=spaces,breaks=ends,paragraphs=breaks,split=0,marks=marks,gaps=gaps)
def armtest(k):
 try:
  _,r,p=playplan(k)
  return k,p['marks'],min(p['gaps']),min(p['space']),[' '.join(x['word']for x in t)for t in r]
 except Exception as e:return k,str(e),0,0,[]
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4) as pool:z=list(pool.map(armtest,W))
 write(D/'left-test.json',z)
 print('held',[(k,q)for k,q,t,u,l in z if not t])
 for k,q,t,u,l in z:
  if k in ['w020','w004','w014','w006','w088','w023']and t:print(k,t,u,q,l)
