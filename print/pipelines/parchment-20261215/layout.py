from intent import *
from marks import marks as checkplay
import hashlib
def closed(r):
 a,b,d,e=zip(*r)
 return [min(a),min(b),max(d),max(e)]
def spread(gaps,room,limit):
 gaps=list(gaps);rest=room
 for i in range(limit):
  for n in range(len(gaps)):
   if rest==0:break
   gaps[n]+=1;rest-=1
 return gaps,rest
def arrangement(k):
 z,g,p,w,im,S=init(k)
 cost,axis,L,ot,nt,arr,nh,vg,ng,free,full,compact=choose(k,g,w,S)
 assert free>=0
 # Allocate most extra space to the verse rows and the two longer lettered areas.
 radii=[len(ot[2])-1,len(nt[2])-1,3,1,1]
 gains=[0]*5
 for unit in range(free):
  j=min(range(5),key=lambda j:gains[j]/radii[j])
  gains[j]+=1
 vo,vn,nn,dv,dn=gains;vg+=dv;ng+=dn
 vtop=TOP;vfoot=TOP+ot[0]+vo+vg+nt[0]+vn
 bar=vfoot+ng//2;mid=TOP+ot[0]+vo+vg//2
 notesy=vfoot+ng
 left=axis+21;wide=RIGHT-left
 roles=[];desc=[];coords={};ability=[];splits=[];verses=[]
 h0=g[0][0]
 coords[0]=((LEFT+axis-22-h0[1])//2,656)
 roof=coords[0][1]+h0[2]+17
 assert roof<=706
 gaps=[e[1]for e in L[1:]]
 remaining=END-roof-sum(gaps)-sum(e[0][1]for e in L)
 assert remaining>=0
 # Equalize baselines first. Preserve deliberate paragraph air.
 extra=min(remaining,20*len(gaps))
 for _ in range(extra):
  def rank(j):
   a,d=L[j][0],L[j+1][0]
   return a[1]-a[2]+gaps[j]+d[2]-(14 if L[j+1][1]>=20 else 0)
  gaps[min(range(len(gaps)),key=rank)]+=1
 y=roof+(remaining-extra)//3
 ability=[[0]]
 inset=min(7,axis-LEFT-23-max(row[0] for row,*_ in L))
 for m,((width,ht,up,tiles),gap,i,j)in enumerate(L):
  if gap>=20:
   assert m and w[i-1].endswith(('.','?','!'))
   splits.append(y-gaps[m-1]//2)
  ability.append(list(range(i,j)))
  for n,x,dy in tiles:coords[n]=(LEFT+inset+x,y+dy)
  y+=ht+(gaps[m]if m<len(gaps)else 0)
 assert y<=END and [a for ln in ability for a in ln]==list(range(len(w)))
 # Coordinates for every study ink run are integral. No type rasterization.
 def put(a,x,y,group,tag=None):
  x0,y0,_,_=a['b'];dst=list(c.translate(a['b'],x-x0,y-y0))
  assert left<=x<dst[2]<=RIGHT and TOP<=y<dst[3]<=END,(k,a['role'],dst)
  roles.append((a,dict(role=tag or a['role'],group=group,src=a['b'],dst=dst,text=a['text'],count=a['mask'].histogram()[255],scale=1,ids=a.get('ids',[]),mask=c.pixels(a['mask']))))
 # Use original source partition validated against the registered runs. No prior plate pixels.
 head,ts,_=q.atoms(k)
 for block,add,j,y in [(ot,vo,1,TOP),(nt,vn,3,TOP+ot[0]+vo+vg)]:
  height,score,rows,dist,space=block
  dist,rem=spread(dist,add,16);y+=rem//2
  ref,terms,_,_=q.verse_parts(k,j)
  parts=[v.labels(k)[j-1],ref,*terms]
  assert ref['text']==z['card'][('OT'if j==1 else 'NT')+'_VERSE_REF']
  original=[a for a in z['fields']if a['group'] in [j-1,j]]
  refid=g[(j+1)//2][0][0];ledger=[];ns=[]
  for l,(rw,hh,_,t) in enumerate(rows):
   x=left+(wide-rw)//2
   # Shift BROTHER's complete line together for the three dots at 300 dpi.
   if k=='w021' and j==1 and l==3:
    assert (x,y,x+rw,y+hh)==(514,766,947,792)
    x-=1;y-=2
   ledger.append((x,y,x+rw,y+hh))
   for a,(n,u,dy)in enumerate(t):
    i=n-refid;piece=parts[i]
    assert list(piece['b'])==original[i]['src'] and c.pixels(piece['mask'])==original[i]['mask']
    put(piece,x+u,y+dy,j if i else j-1,'v%d.%d.%d'%(j,l,a));ns.append(i)
   y+=hh+(dist[l]if l<len(dist)else 0)
  assert ns==list(range(len(parts)))
  verses.append(dict(verse=j,intro=1,rows=ledger))
 # Centre each language independently. The two script words may borrow the gap
 # in the hairline. Never overlap the scripts or drop accents to make them fit.
 sz,rem=spread(nh[:3],nn,10)
 script=notesy+sz[0];trans=script+sz[1];cy=trans+sz[2]
 (a,m,wa,ha,ga),(d,n,wd,hd,gd)=arr
 midx=left+wide//2
 lo=left+max(wa[m+1:])+8;hi=RIGHT-max(wd[2:])-8
 sub=max(lo,min(hi,midx));assert lo<=sub<=hi
 dash=left+wide//2 if not full else left+(wide+wa[0]-wd[0])//2
 assert dash>=left+max(wa[:m])+8 and dash<=RIGHT-wd[0]-8
 xc=[(left+sub-8)//2,(sub+8+RIGHT)//2]
 X=wa[m];Y=wd[1]
 ax=max(left,min(xc[0]-X//2,RIGHT-X-Y-12))
 bx=min(RIGHT-Y,max(xc[1]-Y//2,ax+X+12))
 assert ax+X+12<=bx
 for idx,(rows,cap,widths,hh,gap)in enumerate(arr):
  ry=notesy
  avail=END-cy-sum(hh[cap+2:])-sum(gap[cap+2:])
  assert avail>=0
  rg,_=spread(gap[cap+2:],avail,7)
  for i,group in enumerate(rows):
   cx=xc[idx];x=cx-widths[i]//2
   if i<cap:
    x=((left+dash-8)if not idx else(dash+8+RIGHT))//2-widths[i]//2
    if idx:ry+=(script-notesy-hh[0]-max(10,gap[0]))//2
   if i==cap:ry=script;x=(ax,bx)[idx]
   if i==cap+1:ry=trans
   if i==cap+2:ry=cy
   for f,dx in group:put(f,x+dx,ry+hh[i]-v.ht(f),4+idx)
   if i+1<len(rows):ry+=hh[i]+(rg[i-cap-2]if i>=cap+2 else gap[i])
 assert len(coords)==len(w)
 positions=[coords[n] for n in range(len(w))]
 boxes=[[x,y,x+g[0][n][1],y+g[0][n][2]]for n,(x,y)in enumerate(positions)]
 meta=dict(axis=axis,bar=bar,mid=mid,splits=splits,head=656+h0[2]//2,lines=verses,script=script,trans=trans,notes=notesy,dash=dash,sub=sub,full=full,compact=compact,ability=ability,positions=positions,boxes=boxes,marks=[closed(boxes[n]for n in ln)for ln in ability])
 return im,z,[head]+ts,roles,meta
