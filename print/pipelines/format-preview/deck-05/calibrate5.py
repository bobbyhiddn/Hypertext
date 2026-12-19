"""Register an intact same-role pair to a known cap width without changing aspect ratio."""
from search5 import *
from ink import plot
@cache
def reference5():
 k='w011';cc,h,x,p,lut=trouble(k)
 ix=x[0];bb,pts,f=cc[ix]
 require(tuple(bb)==(329,697,367,740) and disputed[k]['tokens'][16]=='LORE')
 base=sites(k)[16][2]
 a=next(i for i in lut if cc[i][0]==(859,724,874,746))
 require(lut[a]==25 and disputed[k]['tokens'][25]=='your')
 top={(u-521,v-27) for u,v in cc[a][1]}
 require(len(top&set(pts))>=.94*len(top))
 return set(pts),top
@cache
def source5a(k):
 matches=[cl for i,t,cl in ranges5(k) if t=='LORE']
 cl=matches[0]
 require(len(cl)==3)
 tile=phrase(cl,[(2,0,0)])
 return tile,cl
def uniform5(tile,x,y,ratio):
 u,v,t=plot(tile,x,y,ratio)
 # Same red threshold and neutral paper as a native source mask.
 bg=Image.new('RGB',t.size,'#FFF6E0')
 bg.paste(t,(0,0),t.getchannel('A'))
 q={(u+i%t.width,v+i//t.width) for i,z in enumerate(bg.getchannel('R').tobytes()) if z<155}
 fringe={(u+i%t.width,v+i//t.width):c for i,c in enumerate(t.get_flattened_data()) if c[3]>0}
 return box(q),sorted(q),fringe
def register_re(k):
 target,top=reference5()
 tile,cl=source5a(k)
 l,t,r,b=tile['b']
 best=None
 for width in [36,36.5,37,37.5,38,38.5,39]:
  gain=width/(r-l)
  if abs(gain*(b-t)-23)>2:continue
  for dx in (0,.25,-.25,.5,-.5,1,-1):
   for dy in (0,.25,-.25,.5,-.5,1,-1):
    x=348-width/2+dx;y=728.5-gain*(b-t)/2+dy
    bb,q,f=uniform5(tile,x,y,gain)
    if bb[0]<329 or bb[2]>368 or bb[1]<716 or bb[3]>741:continue
    mapped=top|set(q)
    hits=len(mapped&target)
    ratio=hits/len(target);f1=2*hits/(len(target)+len(mapped))
    rec=(min(ratio,f1),ratio,f1,len(set(q)&target)/len(q),k,x,y,gain,bb,len(q))
    if best is None or rec>best:best=rec
 return best
if __name__=='__main__':
 for k in ('w016','w028','w030','w035','w056','w079','w083','w088'):
  print(k,register_re(k))
