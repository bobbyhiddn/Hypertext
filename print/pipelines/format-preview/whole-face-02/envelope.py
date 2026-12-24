"""Numerical upper envelopes for spacing only. NO separations, glyph masks or art output.
Replace *whole ambiguous components* on BOTH affected lines by local clearance
rectangles. No dark pixel ownership is inferred inside them. Widths at these
contacts are conditional on the measured midline bounds, with a safety allowance.
"""
from common import *
from spans_review import planes
from itertools import pairwise
from functools import cache

def safeguards(k):
 im=source(k);m=prior16[k]
 data,_,_=read_lines(k,im)
 assert content(k).split()==m['tokens']
 rows=list(planes(k))
 asc=max(b-min(y for x,y in q) for i,c,t,j,b,q in rows)
 desc=max(max(y for x,y in q)+1-b for i,c,t,j,b,q in rows)
 guard=max(asc,22)+1,max(6,desc)+1
 blocks=[];reservations=[]
 for i,c,boxes,skip,base,clean in rows:
  # Take the measured midline width or the COMPLETE bound if it extends further.
  # Do not grant breaks to a small gap or to a large space inside a word.
  ends=[(a+b)//2 for (_,a),(b,_) in pairwise(boxes)]
  assert all(not any(x==cut for x,y in clean) for cut in ends),(k,i)
  for (l,r),s,e in zip(boxes,[65]+ends,ends+[970]):
   q=[(x,y-base) for x,y in clean if s<=x<e]
   rects=[]
   for left,right in skip:
    # A registered contact can occupy less than a whole word on either line.
    # Keep both rectangular clearance budgets even though they overlap in the source.
    if right>l-1 and left<r+1:
     rects.append((max(l-1,left-1),min(r+1,right+1)))
   a=min([l]+[x for x,y in q]+[x for x,y in rects])
   z=max([r]+[x+1 for x,y in q]+[h for x,h in rects])
   if rects:reservations.append([len(blocks),i,rects])
   if k=='w054' and i==2 and len(blocks)==len(m['tokens'])-2:
    a=min(a,450)  # include the uncertain fringe above the lower gold rule
   occ=defaultdict(int)
   for x,y in q:occ[y]|=1<<(x-a)
   for u,v in rects:
    word=m['tokens'][len(blocks)]
    # No descender on a plain upright capital, t, h or n. Reserve two
    # rows of overshoot on the relevant entire span even in that case.
    below=guard[1] if any(ch in word for ch in 'gjpqy;,Q') else 2
    for y in range(-guard[0],below):occ[y]|=((1<<(v-u))-1)<<(u-a)
   assert occ
   blocks.append((z-a,occ))
 assert len(blocks)==len(m['tokens'])
 return blocks,reservations,guard

def profiles(blocks):
 @cache
 def band(i,j,gap):
  w=0;rows=defaultdict(int)
  for idx in range(i,j):
   if idx>i:w+=gap
   width,bits=blocks[idx]
   for y,line in bits.items():rows[y]|=line<<w
   w+=width
  # Expand +/-4 native columns for near contacts. A half-column centering
  # difference between lines uses the union of both possible registrations.
  wide={y:(a|(a<<1)|(a<<2)|(a<<3)|(a<<4)|(a<<5)|(a<<6)|(a<<7)|(a<<8)) for y,a in rows.items()}
  return w,min(rows),max(rows)+1,rows,wide
 @cache
 def opposing(i,j,k,gap):
  w,_,lo,_,A=band(i,j,gap)
  v,hi,_,B,_=band(j,k,gap)
  dx=(w-v)//2+4
  if dx<0:A={y:a<<(-dx) for y,a in A.items()};dx=0
  B={y:((a|(a<<1)) if (w-v)%2 else a)<<dx for y,a in B.items()}
  # The first contact fixes the minimum step from baseline to baseline.
  for dist in range(lo-hi,0,-1):
   if any(A.get(b+dist-1,0)&line for b,line in B.items() if b+dist<=lo):return dist
  raise ValueError('two lines have no opposing strokes')
 return band,opposing

def search(k,blocks,n,limit,include3=True):
 m=prior16[k];tok=m['tokens'];cnt=len(tok)
 band,opposing=profiles(blocks)
 f=1+n/100
 head=height(topbox(source(k)))
 options=[]
 for gap in (9,8,7,6,5):
  @cache
  def breaks_from(i,remain):
   if not remain:return [()] if i==cnt else []
   if (sum(w for w,q in blocks[i:])+gap*(cnt-i-remain))*f>878*remain:return []
   out=[]
   for j in range(i+1,cnt+2-remain):
    width=band(i,j,gap)[0]*f
    if width>878:break
    if width<295:continue
    if j<cnt and (tok[j-1] in ('LORE','COMPLEXITY','CONTEXT','or') or tok[j]=='or'):continue
    if tok[j-1]=='up' and j<cnt and tok[j]=='to':continue
    if tok[j-1]=='to' and j>=2 and tok[j-2]=='up':continue
    for rest in breaks_from(j,remain-1):out.append((j,)+rest)
   return out
  for count in (3,4):
   if count==3 and not include3:continue
   for ends in breaks_from(0,count):
    ranges=list(pairwise((0,)+ends))
    metrics=[band(i,j,gap)[:3] for i,j in ranges]
    widths=[round(w*f,2) for w,u,d in metrics]
    steps=[opposing(i,j,l,gap)*f+4 for (i,j),(_,l) in pairwise(ranges)]
    advance=[round(max(max(steps)-2,x),3) for x in steps]
    body=(-metrics[0][1]+metrics[-1][2])*f+sum(advance)
    need=math.ceil((head*f+11+body)-115-1e-6)
    loss=sum((w-sum(widths)/count)**2 for w in widths)/count+(8-gap)**2*1200
    for j in ends[:-1]:
     if tok[j-1] in ('the','an','a','any','of','on','to','your','at','from','and','that','one','into','those','in','has','whose','my'):loss+=17000
     if tok[j-1][-1] in ';.,':loss-=13500
    spare=limit-need
    result=dict(ends=list(ends),text=[' '.join(tok[i:j]) for i,j in ranges],widths=widths,
      heading_h=head,gap=gap,steps=advance,extents=[[-u,d] for w,u,d in metrics],
      height=round(body+head*f+11,3),need=need,spare=spare,available=limit)
    score=(max(0,-spare),count,loss+1200*max(0,6-spare))
    options.append((score,result))
 assert options,k
 z=min(options,key=lambda p:p[0])[1]
 z['choices']=len(options)
 z['minimum']=min(p['need'] for s,p in options)
 assert ' '.join(z['text']).split()==tok
 return z

if __name__=='__main__':
 for k in ['w006','w023']+sorted(set(prior16)-{'w006','w023'}):
  blocks,res,guard=safeguards(k)
  print(k,guard,res if k in ('w006','w023','w052','w054') else len(res),flush=True)
  for n in (15,20):
   z=search(k,blocks,n,prior16[k]['capacity'])
   print(n,z if k in ('w006','w023') else [z['ends'],z['widths'],z['minimum'],z['spare']],flush=True)
