from fragments import *
import plates150
def dot(k,cc,pts):
 require(k=='w052')
 im=original(k)[0];roi=(244,690,273,722)
 old=set(cc[21][1]);require(cc[21][0]==(250,694,270,720))
 pick=[a for a in plates150.carriers(im,roi) if old&set(a[1])]
 require(len(pick)==2)
 coverage=set();notes=[]
 for b,q,f in pick:
  i={(256,694,270,717):3,(250,716,255,720):19}[b]
  require(set(q).issubset(old) and not coverage.intersection(q))
  cc.append((b,q,{p:cc[21][2][p] for p in f if p in cc[21][2]}))
  pts[i].append((len(cc)-1,0,0));coverage.update(q);notes.append([i,b,len(q)])
 require(all(150<=im.getpixel(z)[0]<155 for z in old-coverage))
 require(set(cc[-1][2]).isdisjoint(cc[-2][2]))
 for p,c in cc[21][2].items():
  if p not in cc[-1][2] and p not in cc[-2][2]:
   require(im.getpixel(p)[0]>=150,k,p)
   n=min([-1,-2],key=lambda n:min((x-p[0])**2+(y-p[1])**2 for x,y in cc[n][1]))
   cc[n][2][p]=c
 require((cc[-1][2]|cc[-2][2])==cc[21][2])
 return dict(link=cc[21][0],count=len(old),cores=notes,threshold=150,fringe_retained=len(old-coverage))
