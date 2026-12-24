"""Compare whole original ability components in their recorded word positions, with no rescaling."""
from register5 import *
from statistics import median
from collections import defaultdict
from functools import lru_cache
# Character offsets into closed, ordered spans. Number of shapes must match.
sites5={'LORE':[(('L','O','RE'),2),(('L','O','R','E'),(2,3))],
 'type':[(('typ','e'),0),(('ty','p','e'),(0,1)),(('t','y','p','e'),(0,1,2))],
 'bottom':[(('b','o','tt','o','m'),0),(('b','o','t','t','o','m'),0)],
 'Tower':[(('T','o','w','e','r'),0)],'Pages':[(('P','a','g','e','s'),2)],
 'your':[(('y','o','u','r'),0)],'cards':[(('c','a','r','d','s'),3)],
 'add':[(('a','d','d'),1),(('a','d','d'),2)],'and':[(('a','n','d'),2)],
 'gain':[(('g','a','i','dot','n'),0),(('g','a','dot','i','n'),0)]}
def ranges5(k):
 if k in joins:
  cc,h,cross,ps,lut=trouble(k)
  for j,s in enumerate(disputed[k]['tokens']):
   if any(j==c[0] for pair in goals[k] for c in pair):continue
   yield j,s,[cc[i] for i,x,y in sorted(ps[j])]
 elif k in simple+more:
  cc=shapes(k)[1];ls=shapes(k)[2]
  for j,(s,n,l,r,w) in enumerate(stats(k)[1]):
   yield j,s,[cc[x] for x in ls[n]['ids'] if l<=cc[x][0][0] and cc[x][0][2]<=r]
 elif k in ('w013','w023'):
  cc,h=scan(k);regs=sites(k)
  if k=='w023':return
  ps,lut=assign(k,cc,set())
  words0=wordcopy(k)['ABILITY_TEXT'].split()
  require(len(words0)==len(regs))
  for j,s in enumerate(words0):yield j,s,[cc[i] for i,x,y in sorted(ps[j])]
def options5(k):
 for j,s,cl in ranges5(k):
  raw=s.rstrip('.;,')
  if raw not in sites5:continue
  if s!=raw:
   if len(s)-len(raw)>1 or s[-1]!='.':continue
   if not (cl[-1][0][3]-cl[-1][0][1]<=7):continue
   cl=cl[:-1]
  for ss,t in sites5[raw]:
   if len(ss)!=len(cl):continue
   it=t if isinstance(t,tuple) else (t,)
   picked=[cl[i] for i in it];glyph=''.join(ss[i] for i in it)
   require(glyph in raw)
   pts=set(p for b,m,f in picked for p in m)
   require(len(pts)==sum(len(m) for b,m,f in picked))
   b=box(pts)
   if glyph=='g' and b[3]-b[1]<19:continue
   if glyph=='T' and b[2]-b[0]<13:continue
   yield glyph,(k,j,s,[a[0] for a in picked]),b,pts
def candidates5(k,n,idx,d):
 cc,h,cross,ps,lut=trouble(k)
 target=set(cc[cross[n]][1]);x0,y0,x1,y1=box(target)
 j,gl,x=goals[k][n][idx]
 rest=set(p for i,_,_ in ps[j] for p in cc[i][1])
 all5=[]
 for desc,b,pts in d[gl]:
  if gl=='y' and desc[0]!=k:continue
  if gl=='d' and desc[0]!=k:continue
  if desc[0]==k and desc[1]==j:continue
  a,t,r,v=b
  for l in range(x-4,x+5):
   for o in range(-2,3):
    top=(y1-v+t if idx else y0)+o
    moved={(p+l-a,q+top-t) for p,q in pts}
    frac=len(target&moved)/len(pts)
    if frac<.80 or rest&moved:continue
    all5.append((2*len(moved&target)-len(moved),frac,desc,l,top,moved))
 return sorted(all5,key=lambda z:-z[0])[:100]
def search5(k,d):
 cc,h,cross,ps,lut=trouble(k);n=len(cross)-1
 target=set(cc[cross[n]][1]);best={}
 a,b=[candidates5(k,n,i,d) for i in (0,1)]
 for f in a:
  for g in b:
   mapped=f[-1]|g[-1];hits=len(mapped&target)
   cov=hits/len(target);overlap=2*hits/(len(mapped)+len(target))
   score=min(cov,overlap)
   rec=(score,cov,overlap,f[1:-1],g[1:-1])
   key=(f[2][0],g[2][0])
   if key not in best or best[key][0]<score:best[key]=rec
 return sorted(best.values(),key=lambda v:-v[0]),(len(a),len(b))
def source5():
 d=defaultdict(list)
 for k in sorted(words):
  if not any(s.rstrip('.;,') in sites5 for s in wordcopy(k)['ABILITY_TEXT'].split()):continue
  for g,z,b,p in options5(k):d[g].append((z,b,p))
 return d
if __name__=='__main__':
 d=source5()
 for g in sorted(d):print(g,len(d[g]))
 for k in hard5:
  choices,num=search5(k,d)
  print(k,num,len(choices))
  for row in choices[:5]:print([round(t,4) for t in row[:3]],[(round(f,3),z,x,y) for f,z,x,y in row[3:]])
  for row in choices[:1]:
   for j,(f,z,x,y) in enumerate(row[3:]):
    print('check',z[0],z[1],[(s,[a[0] for a in vs]) for i,s,vs in ranges5(z[0]) if i==z[1]])
