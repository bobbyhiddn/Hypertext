"""Non-rendering diagram tests. Native half-open rectangles. Ribbons in trim units."""
from axis import *
from lineslots import xs
from ribbon_check import study
from itertools import pairwise
def occupied(im,r,cut=140):
 l,t,R,b=r
 return [(x+l,y+l) for x,y in spans(dark(im.crop(r),cut).getprojection()[0])]
def trim_edges(im,t,b):
 # Actual rail intrusions. Never assume that the table's field spans the whole card.
 edge=occupied(im,(66,t,967,b),160)
 left=max(r for l,r in edge if r<=113)
 right=min(l for l,r in edge if l>=922)
 return left,right

def typed(k,n,im):
 old=prior30[k]['15']['row'];f=(100+n)/100
 # Verify all symbols independently at multiple thresholds.
 cy,t,b,pl,_=xs(k)
 m=lots[k]['cards']
 assert len(pl)==m-1-int(k=='l019')
 top=ink(im,[108,740,925,t],140)
 low=ink(im,[108,b,925,906],140)
 corners=occupied(im,(108,b,925,906))
 assert len(corners)==m
 split=[(right+left)/2 for (_,right),(left,_) in pairwise(corners)]
 limits=[]
 for j,(x1,x2) in enumerate(zip([108]+split,split+[925])):
  a=ink(im,[math.floor(x1),740,math.ceil(x2),t],140)
  l,r=corners[j];limits.append((min(l,a[0]),max(r,a[2])))
  assert min(l,a[0])>x1 and max(r,a[2])<x2,(k,j)
 origins=old['original']
 labels=[]
 for j,rect in enumerate(old['source_labels']):
  if rect is None:
   assert k=='l027' and j>=5
   labels.append(None);continue
  l,ty,r,by=rect
  z=ink(im,[l-1,t,r+1,b],140)
  labels.append(z)
 widths=[math.ceil(width(z)*f) if z else 80 for z in labels]
 signs=[]
 for j,(l,r) in enumerate(old['source_operators']):
  if k=='l019' and j==3:
   assert (l,r)==(642,646)
   signs.append(16)
  else:
   sign=ink(im,[l-1,t,r+1,b],140)
   signs.append(max(width(sign),r-l))
 assert m==len(widths)==len(signs)+1
 hh=max([math.ceil(height(z)*f) for z in labels if z]+[q[-1] for q in pl])
 vertical=(low[1]-top[3]-hh)/2
 assert vertical>=4,(k,vertical)
 dY=-11 if k=='l027' else 0
 if dY:assert im.crop((103,top[1]-22,932,top[1])).convert('L').getextrema()[0]>=150
 rim=trim_edges(im,top[1]+dY,low[3]+dY)
 # Measure the full span of upper crowns/icons AND lower corners around the same axis.
 left=[max(w/2,c-a) for c,(a,b),w in zip(origins,limits,widths)]
 right=[max(w/2,b-c) for c,(a,b),w in zip(origins,limits,widths)]
 lc=[c-a for c,(a,b) in zip(origins,limits)]
 rc=[b-c for c,(a,b) in zip(origins,limits)]
 def try_fit(pad,guard,delta):
  L,R=rim[0]+guard,rim[1]-guard
  L,R=max(94,L),min(940,R)
  A=[max(c-delta,L+p) for p,c in zip(left,origins)]
  Z=[min(c+delta,R-q) for q,c in zip(right,origins)]
  stride=[max(rc[j]+lc[j+1]+5,(widths[j]+widths[j+1])/2+v+2*pad) for j,v in enumerate(signs)]
  if k=='l027':
   # Reference 6 and 7 and the complete brace translate together.
   dist=origins[-1]-origins[-2]
   if stride[-1]>dist:return None
   A[-2]=max(A[-2],A[-1]-dist,L+origins[-2]-689)
   Z[-2]=min(Z[-2],Z[-1]-dist,R+origins[-2]-905)
   stride[-1]=dist
  for j,s in enumerate(stride):A[j+1]=max(A[j+1],A[j]+s)
  for j in reversed(range(m-1)):Z[j]=min(Z[j],Z[j+1]-stride[j])
  if any(l>r for l,r in zip(A,Z)):return None
  centers=[]
  for j,c in enumerate(origins):
   lower=max(A[j],centers[-1]+stride[j-1]) if j else A[j]
   centers.append(min(Z[j],max(c,lower)))
  if k=='l027':centers[-1]=centers[-2]+dist
  return centers
 solution=None
 for pad in [8,7,6,5]:
  for guard in [16,15,14,13,12,11,10]:
   for delta in range(61):
    u=try_fit(pad,guard,delta)
    if u:break
   if u:break
  if u:solution=u;break
 if not solution:return dict(feasible=False,label_widths=widths,sign_widths=signs,rim=rim,space_y=vertical)
 u=solution
 positions=[(u[j]+widths[j]/2+u[j+1]-widths[j+1]/2)/2 for j in range(m-1)]
 side=min(u[0]-left[0]-rim[0],rim[1]-u[-1]-right[-1])
 horizontal=min((v-y-(widths[j]+widths[j+1])/2-signs[j])/2 for j,(y,v) in enumerate(pairwise(u)))
 corner=min(v-y-rc[j]-lc[j+1] for j,(y,v) in enumerate(pairwise(u)))
 assert side>=guard and horizontal>=pad and corner>=5
 info=dict(feasible=True,origin_x=origins,center_x=u,center_y=(top[3]+low[1])/2+dY,move_y=dY,
  label_widths=widths,sign_x=positions,sign_widths=signs,observed=pl,
  height=hh,crown_limits=limits,rim=rim,side_air=side,vertical_air=vertical,sign_air=horizontal,corner_air=corner,
  icon_bounds=[top[1]+dY,top[3]+dY],lower_bounds=[low[1]+dY,low[3]+dY],
  span=u[-1]+right[-1]-u[0]+left[0])
 if k=='l027':info['pair']=pair_test(im,u,origins,dY,low,f)
 return info
def pair_test(im,pts,origin,dy,low,f):
 assert pts[6]-origin[6]==pts[5]-origin[5]
 dx=pts[5]-origin[5]
 brace=ink(im,[670,905,917,933],140)
 tag=ink(im,[682,933,917,966],140)
 assert brace==[689,907,905,931],brace
 bar=[brace[0]+dx,brace[1]+dy,brace[2]+dx,brace[3]+dy]
 # Find the true bottom point of the brace. The two blanks retain their span.
 mid=(bar[0]+bar[2])/2
 w=math.ceil(width(tag)*f);h=math.ceil(height(tag)*f)
 bottom=ink(im,[660,964,925,988],140)[1]
 spare=(bottom-bar[3]-h)/2
 y=bar[3]+spare
 assert min(spare,bar[1]-(low[3]+dy))>=4
 assert pts[5]<mid-w/2<mid+w/2<pts[6]
 assert abs(mid-(pts[5]+pts[6])/2)<=1
 assert bar[0]>=pts[4]+53 and bar[2]<=940
 return dict(source=tag,caption=[mid-w/2,y,mid+w/2,y+h],brace=bar,
   span=[6,7],between=spare,below_corners=bar[1]-(low[3]+dy),rail=bottom)

bounds={'l001':(986,1031,1106),'l015':(986,1031,1106),'l016':(913,961,1027),
        'l026':(874,919,964),'l030':(852,901,964)}
def grouped(k,n,im):
 groups=edition[k]['rules']['recipe']['groups']
 size=sum(g['count'] for g in groups)
 plus=marks(im,k,140);f=1+n/100
 assert len(groups)==2 and len(plus)==size-1
 t,b,floor=bounds[k]
 assert floor<=ink(im,[125,floor-3,905,floor+15],140)[1]<=floor+1
 # Grouped rows do not move. Detect both uprights per slot or one continuous base.
 a,r={'l026':(841,870),'l030':(829,848)}.get(k,(871,901))
 lines=occupied(im,(106,a,923,r))
 if k in ('l026','l030'):
  assert len(lines)==2*size,(k,lines)
  lines=[(l,R) for (l,_),(_,R) in zip(lines[::2],lines[1::2])]
 assert len(lines)==size
 sign_air=min(min(x-math.ceil(w/2)-2-lines[j][1],lines[j+1][0]-x-math.ceil(w/2)-2) for j,(x,y,w,h) in enumerate(plus))
 # Here this horizontal distance is conservative even for open sides.
 assert sign_air>=0,(k,sign_air)
 # The horizontal projection ignores the opening at the sides. Measure actual
 # contiguous paper around the entire plus, separately from that lower bound.
 sign_fields=[]
 for j,(x,y,w,h) in enumerate(plus):
  touching=[q for q in parts(im,(x-32,y-27,x+32,y+27),140) if q[0]<=x<q[2] and q[1]<=y<q[3]]
  assert len(touching)==1
  q=touching[0]
  assert width(q)==w and height(q)==h
  i=0
  while i<14:
   d=i+1
   r=im.crop((q[0]-d,q[1]-d,q[2]+d,q[3]+d))
   proj=dark(r,140).getprojection()
   if any(a[0] or a[-1] for a in proj):break
   i=d
  sign_fields.append(i)
 assert min(sign_fields)>=4,(k,sign_fields)
 pos=0;caps=[];braces=[]
 for i,(zone,g) in enumerate(zip(groupBoxes[k],groups)):
  src=ink(im,trim_to_native(zone),140)
  w,h=math.ceil(width(src)*f),math.ceil(height(src)*f)
  l=lines[pos][0];r=lines[pos+g['count']-1][1]
  if g['count']>1:
   brace=ink(im,[l-6,t,r+6,b],140)
   assert abs(brace[0]-l)<5 and abs(brace[2]-r)<5,(k,l,r,brace)
   ceiling=brace[3]
   c=(brace[0]+brace[2])/2
   # Outer caption should extend by less than a quarter slot into either side.
   assert w<=width(brace)+(lines[pos][1]-l)*.9
  else:
   brace=None;c=(l+r)/2;ceiling=1028 if k=='l001' else 875
  braces.append(brace)
  x=min(936-w/2,max(c,98+w/2))
  y=max(ceiling+6,min((src[1]+src[3]-h)/2,floor-h-6))
  assert min(y-ceiling,floor-y-h)>=6,(k,src,y)
  assert abs(x-c)<=4
  assert l-34<x-w/2 and x+w/2<r+34
  caps.append(dict(text=g['caption'],slots=[pos+1,pos+g['count']],source=src,
    caption=[x-w/2,y,x+w/2,y+h],air=min(y-ceiling,floor-y-h)))
  if k not in ('l001','l015'):
   inside=trim_edges(im,math.floor(y)-4,math.ceil(y+h)+4)
   assert x-w/2>=inside[0]+9 and x+w/2<=inside[1]-9
  pos+=g['count']
 assert pos==size
 gap=caps[1]['caption'][0]-caps[0]['caption'][2]
 assert gap>=6 and caps[0]['caption'][2]<=lines[groups[0]['count']][0]-5
 assert caps[1]['caption'][0]>=lines[groups[0]['count']-1][1]+5
 return dict(feasible=True,slots=lines,projected_air=sign_air,sign_air=min(sign_fields),observed=plus,captions=caps,braces=braces,caption_gap=gap,rail=floor)

def summarize():
 out={}
 for k in sorted(prior30):
  im=source(k);out[k]={}
  for n in (15,20):
   z=(grouped if k in groupBoxes else typed)(k,n,im)
   assert z['feasible'],k
   stripe=study(k,n)
   notch=14 if n==15 else 4
   stripe.update(side_zone=624,notch=notch,rail=3,outline=11,navy=stripe['tail']-14-notch)
   assert stripe['navy']>=6 and stripe['side']>=7
   out[k][str(n)]=dict(diagram=z,ribbon=stripe,missing=int(k=='l019'))
   if k=='l027':print(k,n,z)
   if k in groupBoxes:print(k,n,z['sign_air'],z['caption_gap'],[w['caption'] for w in z['captions']])
 for n in ['15','20']:
  typed_rows=[row[n]['diagram'] for name,row in out.items() if name not in groupBoxes]
  print(n,'minima',[(prop,min(r[prop] for r in typed_rows)) for prop in ['corner_air','sign_air','vertical_air','side_air']])
 save(here/'lot-checks.json',out)
if __name__=='__main__':summarize()
