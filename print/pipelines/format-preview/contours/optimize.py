from contour import *
def minlead(k,n):
 im,d,pts=regions(k);f=1+n/100
 head=ink(im,[420,656,612,685],156)
 p=pieces_for(d,pts,6)
 @lru_cache(None)
 def one(seg,gap):return profile(p,seg,gap)
 routes=choices(p,878/f,3,5)
 stats=[]
 for seq in routes:
  for gap in (99,9,8,7,6,5):
   lines=[one(v,gap) for v in seq];w=[round(r[0]*f,2) for r in lines]
   if max(w)>878:continue
   for air in (4,3):
    pitch=[]
    for above,below in zip(lines,lines[1:]):
     a,_,lo,_=above;b,hi,_,_=below;dx=(b-a)/2
     pitch.append(round(max(top-hi.get(x+inc,999) for x,top in lo.items() for inc in range(math.floor(dx)-4,math.ceil(dx)+5))*f+air,3))
    h=(height(head)-min(lines[0][1].values())+max(lines[-1][2].values()))*f
    H=sum(pitch)+h+11
    stats.append((round(H-115,4),air,gap,seq,w,pitch))
 for air in [4,3]:
  for gap in [99,7,6,5]:
   feasible=[z for z in stats if z[1]==air and z[2]==gap]
   if feasible:print(k,n,min(feasible))
if __name__=='__main__':
 for n in (15,20):minlead('w013',n)
