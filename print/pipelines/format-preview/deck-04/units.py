"""Register by source order. Keep narrow spaces, including their ink, inside one unit."""
from census import *
from functools import cache
from statistics import median
from itertools import groupby
from ink import plot
from PIL import ImageChops,ImageFilter,ImageDraw
from audit import trimbox,measure,issues
pending=read(root/'remaining.json')
require(digest(root/'remaining.json').startswith('44252c4661fc67b8'))
simple=[k for k,q in pending.items() if q['status'].startswith('one')]
more=[k for k,q in pending.items() if q['status'].startswith('phrase')]
joins=[k for k,q in pending.items() if q['status']=='contact']
require([len(z) for z in (simple,more,joins)]==[11,61,13])
def intervals0(columns):
 return [(a+1,b) for a,b in pairwise(sorted(columns)) if a+1<b]
@lru_cache(2)
def shapes(k):
 cc,h=scan(k);parts,lut=assign(k,cc,set());seq=sites(k)
 require(set(lut)==set(range(len(cc))) and len(seq)==len(parts))
 lines=[]
 for i,grp in groupby(enumerate(seq),lambda a:a[1][0]):
  rows0=list(grp)
  for j,_ in rows0:
   require(phrase(cc,parts[j])['digest']==pending[k]['runs'][j]['ink'])
  _,ctr,base,_,_=rows0[0][1]
  ids=[n for j,_ in rows0 for n,_,_ in parts[j]]
  q=[p for n in ids for p in cc[n][1]]
  a,b,r,d=box(q)
  require(b<=ctr<base<=d+1)
  def gaps(t,z):return intervals0({x for x,y in q if t<=y<z})
  full=gaps(b,d)
  center=gaps(ctr-6,ctr+7)
  table=[]
  for x,y in full:
   span=max((v-u for u,v in center if u<=x<y<=v),default=0)
   table.append((x,y,y-x,span))
  lines.append(dict(l=a,r=r,line=i,base=base,ctr=ctr,ids=ids,table=table))
 return dict(h,base=h['b'][3]),cc,lines
def cuts(k,lim):
 h,cc,lines=shapes(k)
 return [[(a,b,w,c) for a,b,w,c in row['table'] if w>=lim] for row in lines]
def stats(k):
 h,cc,lines=shapes(k)
 ts=wordcopy(k)['ABILITY_TEXT'].split()
 n=len(ts)
 lim=next((i for i in range(6,1,-1) if sum(len(p)+1 for p in cuts(k,i))==n),None)
 if lim is None:return ('hold',k,n,[(j,sum(len(p)+1 for p in cuts(k,j))) for j in range(6,1,-1)])
 regs=[]
 for j,(row,gaps) in enumerate(zip(lines,cuts(k,lim))):
  for l,r in zip([row['l']]+[z[1] for z in gaps],[z[0] for z in gaps]+[row['r']]):
   regs.append((j,l,r))
 require(len(regs)==n)
 return lim,[(t,j,l,r,r-l) for t,(j,l,r) in zip(ts,regs)],cuts(k,lim)
def matches():
 d={}
 ratios=defaultdict(list)
 for k in simple+more:
  z=stats(k)
  if z[0]=='hold':print(z);continue
  d[k]=z
  for t,j,l,r,w in z[1]:ratios[t].append((k,w))
 print('cuts',Counter(q[0] for q in d.values()))
 for k,(lim,q,gaps) in d.items():
  anchors=[w/median(b for a,b in ratios[t] if a!=k) for t,j,l,r,w in q if any(a!=k for a,b in ratios[t])]
  scale=median(anchors)
  bad=[];unknown=[]
  for t,j,l,r,w in q:
   near=[b for a,b in ratios[t] if a!=k]
   if not near:unknown.append((t,w));continue
   err=w/(scale*median(near))
   if abs(err-1)>.16:bad.append((t,w,round(err,2)))
  edge=[(l,w,c) for row in gaps for l,r,w,c in row if w<4 or c<5]
  if bad or edge:print(k,lim,bad,edge)
if __name__=='__main__':matches()
@lru_cache(2)
def compose(k):
 if k in joins:
  from contacts4 import restore
  return restore(k)
 h,cc,lines=shapes(k)
 lim,regs,gaps=stats(k)
 require(type(lim)==int and lim>=3 and h['digest']==pending[k]['heading'])
 ts=[];used=set();evidence=[];start=0
 for row,spaces in zip(lines,gaps):
  i=row['line'];pieces=[(t,x,z) for t,j,x,z,w in regs if j==i]
  require(all(w>=3 and c>=5 for _,_,w,c in spaces))
  inner=[(a,b) for a,b,w,c in row['table'] if w<lim and c>=5 and w>=3]
  if inner:
   # The D in Draw and the first N in NOUN are separated by less than a space.
   require((k,i,inner) in [('w048',0,[(153,156)]),('w034',0,[(243,246)])])
   require(any(t in ('Draw','NOUN') and a<inner[0][0]<inner[0][1]<b for t,a,b in pieces))
  for n,(t,x,z) in enumerate(pieces):
   if n<len(spaces) and spaces[n][2]<4:continue
   tokens=pieces[start:n+1];l=tokens[0][1];r=z
   ids=[j for j in row['ids'] if l<=cc[j][0][0] and cc[j][0][2]<=r]
   require(ids and not (set(ids)&used),k,i,n)
   tile=phrase(cc,[(j,0,0) for j in ids])
   a,b,c,d=tile['b'];require((a,c)==(l,r) and b<=row['ctr']<d and d-b<=45)
   used.update(ids)
   ts.append(dict(tile,origin=i,id=len(ts),token=' '.join(s[0] for s in tokens),base=row['base']))
   start=n+1
  require(start==len(pieces));start=0
  evidence.append(dict(line=i,tokens=pieces,gaps=spaces))
 require(used==set(range(len(cc))) and ' '.join(z['token'] for z in ts)==wordcopy(k)['ABILITY_TEXT'],k)
 if k in simple:
  h0,t0,_=extract(k)
  require(h0['digest']==h['digest'] and [q['digest'] for q in ts]==[q['digest'] for q in t0])
 return h,ts,[],evidence
