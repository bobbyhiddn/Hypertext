"""Evaluate pixel-exact transfers at uniform scale. Preserve the native coverage and RGBA samples.
Never expand a mask or adjust stroke weight. Compare the resulting integer support
to the original at the original threshold, before enlargement for either study.
"""
from capitals5 import *
def grid5(cl,j,scale,x0,y0):
 (l,t,r,b),pts,f=cl[j]
 undo=lambda x,off,a:floor((x+.5-off)/scale)+a
 # Inverse coordinate of the centre of each destination pixel.
 m={(x,y): (undo(x,x0,l),undo(y,y0,t))
   for x in range(floor(x0-2*scale),ceil(x0+(r-l+2)*scale))
   for y in range(floor(y0-2*scale),ceil(y0+(b-t+2)*scale))}
 p=set(pts)
 q=sorted([u for u,v in m.items() if v in p])
 return box(q),q,{u:f[v] for u,v in m.items() if v in f}
def pool5():
 # Only one sample of each repeated row/column configuration is needed.
 target,top=reference5();want=target-top
 for k in ('w028','w056','w020','w021','w072','w014','w001','w076','w066'):
  for j,s,cl in ranges5(k):
   use={'Reveal':[('R',0)],'CONTEXT':[('E',3)],'Each':[('E',0)],'Exchange':[('E',0)],
       'LORE':[('R',2),('E',3)] if k=='w020' else [('RE',2)]}
   if s not in use:continue
   for gl,i in use[s]:
    if gl=='E' and s=='CONTEXT' and k!='w014':continue
    l,t,r,b=cl[i][0];w=r-l;h=b-t
    ref=330 if gl!='E' else 350
    for z in range(100,111):
     sc=z/100
     if abs(sc*h-23)>1.5:continue
     if gl=='RE' and abs(sc*w-38)>2.5:continue
     # Evaluate registration modulo one pixel before integer translations.
     for xo in range(0,8):
      for yo in range(0,8):
       u=xo/8;v=yo/8
       bb,q,colors=grid5(cl,i,sc,u,v)
       for x in range(ref-1,ref+2):
        for y in range(716,719):
         if bb[0]+x<329 or bb[2]+x>368 or bb[3]+y>741:continue
         m=frozenset((a+x,b+y) for a,b in q)
         hits=len(m&want)
         if hits/len(m)<.80:continue
         yield gl,(hits,len(m),k,s,j,i,sc,x+u,y+v),m
def evaluate5():
 target,top=reference5()
 pool=defaultdict(dict)
 for gl,rec,m in pool5():
  if m not in pool[gl]:pool[gl][m]=rec
 def top5(tag):
  return sorted(pool[tag].items(),key=lambda e:(e[1][0],-e[1][1]),reverse=True)[:350]
 def score(m):
  z=top|m;h=len(target&z)
  return min(h/len(target),2*h/(len(z)+len(target))),h,len(z),box(m)
 print('whole',sorted([(score(m),r) for m,r in top5('RE')],reverse=True)[:4])
 print('singles',[(tag,top5(tag)[0][1]) for tag in ('R','E')])
 print('pair',sorted([(score(a|b),r,s) for a,r in top5('R') for b,s in top5('E') if not a&b],reverse=True)[:4])
if __name__=='__main__':evaluate5()
