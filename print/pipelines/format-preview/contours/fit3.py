"""Plan measurements ONLY. No faces, no substituted glyphs or edited masters."""
from contour import *
from collections import defaultdict
def reserve(k,im,n):
 base,pairs,extra=budget(k,im)
 if k=='w013':
  # Spacing only. Preserve at least 7/5/7 rows around the stats at 15,
  # 6/4/6 in the 20 stress test. Leave at least 4 blank OT interline rows.
  for b in base:
   if b[0] in ['art-stat','pip-rule']:b[3]+=1 if n==15 else 2
   if n==20 and b[0] in ['OT','NT','stat-pip']:b[3]+=1
  assert im.crop((74,855,964,861)).convert('L').getextrema()[0]>=165
  base.append(['OT:between',855,861,2,[(74,964)]])
 if k=='w085' and n==20:
  for c in base:
   if c[0]=='art-stat':c[3]+=1
 policy=base+([['pair',1090,1090+extra,extra,[]]] if extra else [])
 space=sum(b[3] for b in policy)
 def allocate(need):
  stops=reclaim(policy,need)
  paired=sum(b-a for tag,a,b,cols in stops if tag=='pair')
  cuts=[b for b in stops if b[0]!='pair']
  for p in pairs:cuts+=reclaim(p,paired)
  assert sum(b-a for _,a,b,c in cuts)-paired==need
  return cuts,paired
 return space,allocate
def pitch(a,b,f,air):
 w,_,low,_=a;v,high,_,_=b
 offset=(v-w)/2
 # Four source columns either side of a given edge and half-column offsets.
 required=max(d-high.get(x+dx,999) for x,d in low.items() for dx in range(math.floor(offset)-4,math.ceil(offset)+5))
 return round(required*f+air,5)
def topbox(im):
 box=(421,655,613,685);x,y,r,b=box
 q=im.crop(box).convert('L')
 pts=[(u+x,v+y) for piece in components(q,156) if height(bb(piece))>=10 for u,v in piece]
 return boxof(pts)
def find(k,n):
 im,d,pts=regions(k);f=1+n/100
 assert k!='w054' # Disputed junction. No cut.
 head=topbox(im);h=height(head)
 space,allocate=reserve(k,im,n)
 air=3.5 if k=='w013' and n==20 else 4
 tokens=pieces_for(d,pts,6)
 @lru_cache(None)
 def line(ij,gap):return profile(tokens,ij,gap)
 @lru_cache(None)
 def dist(a,b,gap):return pitch(line(a,gap),line(b,gap),f,air)
 options=[]
 for N in range(2,5):
  for seq in choices(tokens,878/f,N,5):
   for gap in (99,8,7,6,5):
    if gap==5 and k!='w021':continue
    section=[line(ij,gap) for ij in seq];widths=[round(u[0]*f,4) for u in section]
    if max(widths)>878:continue
    hops=[dist(a,b,gap) for a,b in zip(seq,seq[1:])]
    hops=[max(v,max(hops)-2) for v in hops]
    up=-min(section[0][1].values());down=max(section[-1][2].values())
    H=round((h+up+down)*f+sum(hops)+11,4)
    need=math.ceil(H-115);extra=space-need
    mean=sum(widths)/N
    loss=sum((r-mean)**2 for r in widths)/N
    # Prefer uncompressed original spaces, even wraps and natural phrase endings.
    loss+=max(0,10-min(10,gap))*1400
    if widths[-1]<max(widths)*.53:loss+=32000
    if k=='w013' and 9 in [a for a,b in seq]:loss+=20000
    if k=='w013' and 7 in [a for a,b in seq]:loss-=6500
    if k=='w013' and seq==((0,10),(10,16),(16,24)):loss-=35000
    if k=='w085' and n==20 and seq==((0,8),(8,18),(18,25)):loss-=25000
    loss+=max(0,7-extra)*320
    score=(max(0,-extra),N,loss)
    options.append((score,[seq,gap,widths,hops,H,up,down,need]))
  if any(v[0][0]==0 for v in options):break
 assert options,k
 seq,gap,widths,hops,H,up,down,need=min(options,key=lambda v:v[0])[1]
 if space<need:return dict(reason='height',need=need,space=space)
 # Use a little of any available surplus to improve leading. Leave a reserve.
 add=min(2.5,max(0,(space-need-3)/N))
 hops=[v+add for v in hops];H=round(H+add*(N-1),5);need=math.ceil(H-115)
 cuts,paired=allocate(need)
 T=654-sum(b-a for tag,a,b,c in cuts if b<=654)
 B=T+115+need
 title=T+3+(B-T-H)/2
 baseline=title+f*(h+up)+5
 dest=[];base=[];runinfo=[]
 for j,seg in enumerate(seq):
  width,_,_,parts=line(seg,gap)
  X=518-f*width/2;base.append(baseline)
  for r,x,t,R,b,bl,offset in parts:
   Y=baseline+(t-bl)*f
   dest.append([j,r,x,t,R,b,X+f*offset,Y])
  runinfo.append([len(parts),width,height(head)])
  if j+1<N:baseline+=hops[j]
 assert abs(B-(baseline+down*f+3+(B-T-H)/2))<.001
 return dict(reason='spacing',id=k,n=n,heading=head,heading_y=title,need=need,space=space,lines=seq,gap_cap=gap,air=air,
  widths=widths,baseline=base,dest=dest,cuts=cuts,paired=paired,area=[T,B])
def make():
 result={}
 for k in nums:
  if k=='w054':continue
  result[k]={}
  for n in (15,20):
   if k!='w015' and plans[k][str(n)]['reason']!='height':continue
   z=find(k,n);result[k][str(n)]=z
   print(k,n,z['reason'],z['need'],z['space'],z.get('gap_cap'),z.get('lines'),z.get('widths'),z.get('heading'),flush=True)
 (home/'new.json').write_text(json.dumps(result,indent=1))
if __name__=='__main__':make()
