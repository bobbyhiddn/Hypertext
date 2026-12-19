from spacing import *
# Check each possible line break on native, unsqueezed lettering.
# Leave real air in each column plus a neighbourhood on both sides.
def profile(tokens,ij,gap):
 i,j=ij;sel=tokens[i:j];x=0;parts=[];low={};high={}
 for z,(idx,l,t,r,b,base,q) in enumerate(sel):
  if z:
   prv=sel[z-1]
   natural=(l-prv[3] if idx==prv[0] else 8)
   x+=min(natural,gap)
  parts.append((idx,l,t,r,b,base,x))
  for u,v in q:
   xx=u-l+x;yy=v-base
   low[xx]=max(low.get(xx,-999),yy+1)
   high[xx]=min(high.get(xx,999),yy)
  x+=r-l
 return x,high,low,parts
def measure(f,r1,r2,air):
 w,_,lo,_=r1;v,hi,_,_=r2
 offset=(v-w)/2
 # Require vertical clearance at least air at every x plus a generous guard
 # for neighbouring strokes. Account for half-grid registration.
 dx=math.ceil(air/f)+1;off=math.floor(offset)
 pitch=max(a-hi.get(x+inc,999) for x,a in lo.items() for inc in range(off-dx,off+dx+2))
 return math.ceil(pitch*f+air)
def solve(k,n,space=None,air=4,mg=6,justify=False):
 im,d,pts=regions(k)
 head=ink(im,[420,656,612,685],156)
 h=height(head);f=1+n/100
 if space is None:space=cuts_for(k,im)
 pieces=pieces_for(d,pts,mg)
 options=[]
 @lru_cache(None)
 def build(ij,gap):return profile(pieces,ij,gap)
 for N in range(2,5):
  opts=choices(pieces,878/f,N,m=5 if justify else 6)
  for seq in opts:
   for gap in ([99,9,8,7,6,5] if justify else [99]):
    lengths_=[build(q,gap) for q in seq]
    widths=[round(t[0]*f,2) for t in lengths_]
    if max(widths)>878.00001:continue
    pitches=[measure(f,a,b,air) for a,b in zip(lengths_,lengths_[1:])]
    ascent=-min(lengths_[0][1].values());descent=max(lengths_[-1][2].values())
    pitch=max(pitches)
    # Prefer a common line height. Allow at most two native pixels difference.
    pitches=[max(pitch-2,t) for t in pitches]
    total=11+(h+ascent+descent)*f+sum(pitches)
    demand=math.ceil(total-115-1e-6)
    loss=sum((w-sum(widths)/N)**2 for w in widths)/N
    if widths[-1]<360:loss+=50000
    score=(max(0,demand-space),N,loss+max(0,8-gap)*3200+max(0,12-space+demand)*110)
    options.append((score,dict(k=k,n=n,head=head,need=demand,space=space,air=air,ascent=ascent,descent=descent,
     lines=seq,ws=widths,pitches=pitches,gap=gap,mg=mg,parts=[r[-1] for r in lengths_])))
    break
  if options:break
 return min(options,key=lambda s:s[0])[1]
if __name__=='__main__':
 for k in nums:
  for n in (15,20):
   if k not in ['w013','w054','w056','w085','w015'] and plans[k][str(n)]['reason']!='height':continue
   opts=[solve(k,n,air=a,justify=j) for a,j in [(4,False),(4,True),(3,True)]]
   print(k,n,'space',opts[0]['space'],[(z['need'],z['gap'],z['ws'],z['pitches']) for z in opts],flush=True)
