"""Partition three registered cross-line contacts, with a point ledger for every split."""
from fit import *
import anchor
def playing(k):
 hd,ts,rep=ability(k)
 if k=='w003':
  nh,nt,nr=anchor.collect()
  src=read(F/'mighty-parchment-01/first/checks.json')['tiles']
  ok([q['mask'] for t in src for q in t]==[t['digest'] for t in [nh]+nt])
  ok([i for i,(a,b) in enumerate(zip(ts,nt,strict=True)) if a['digest']!=b['digest']]==[34] and nt[34]['token']=='your')
  return nh,nt,nr
 return hd,ts,rep
# Top of the new line is determined by adjacent ascenders. Keep source originals untouched.
pairs={('w023',3):([423,968,451,1021],541,994),
       ('w014',3):([619,968,637,1024],379,996),
       ('w057',1):([414,841,436,892],422,865)}
def contact(k,j):
 f=v.labels(k)[j]
 box,n,seam=pairs[k,j]
 index=f['components'].index(box)
 cc=list(f['cores'])
 a=cc[index]
 ok(len(a)==n,k,box,len(a))
 # DISCORD: the lower line's joined ff and the first line's g share two rows.
 # Keep each measured source pixel exactly once in the partition.
 def above(x,y):
  if k=='w057':return y<865 or y==865 and x>=425
  return y<seam
 first,second=[[p for p in a if above(*p)==flag] for flag in [True,False]]
 ok(sorted(first+second)==sorted(a) and not set(first)&set(second))
 cc[index]=first;cc.append(second)
 return dict(f,cores=cc,components=[list(v.box(p)) for p in cc]),index
def verse_parts(k,j):
 f=v.labels(k)[j]
 if (k,j) not in pairs and (k,j)!=('w008',1):
  return v.pieces(k,j)
 im=v.master(k)
 if (k,j) in pairs:
  f,ix=contact(k,j)
 skip=stone_excess() if (k,j)==('w008',1) else []
 g=f['components'];top=f['b'][1];mid=top+v.ht(f)/2
 rows=[[n for n,z in enumerate(g) if ((z[1]+z[3])/2<mid)==flag and n not in skip] for flag in (True,False)]
 bounds=[v.getbb([g[i] for i in ids]) for ids in rows]
 ok(all(b-y<=42 for x,y,r,b in bounds),k,j,bounds)
 dash,=[q for q in g if q[2]-q[0]>=18 and q[3]-q[1]<=9 and q[1]<top+29]
 ids=[i for i in rows[0] if g[i][2]<dash[0]]
 rows[0]=[i for i in rows[0] if i not in ids]
 addr=v.asset(im,f,ids);addr['role']+='-ref';addr['text']=v.wordcopy(k)[f['role'].upper()+'_VERSE_REF']
 ok(80<=v.width(addr)<=370 and dash[0]-addr['b'][2]>=4 and all(g[i][0]>=dash[0] for i in rows[0]))
 tiles=[];sizes=[]
 for line,row in enumerate(rows):
  base=round(median(g[i][3] for i in row if g[i][3]-g[i][1]>=16))
  xs={x for i in row for x,y in f['cores'][i]}
  gaps=[(a,b) for a,b in v.intervals0(xs) if b-a>=6 and (line or a>dash[2]+20)]
  left=min(xs)
  for a,b in gaps+[(max(xs)+1,None)]:
   ix=[i for i in row if left<=g[i][0]<g[i][2]<=a]
   ok(ix,k,j,line,left,a)
   tile=v.asset(im,f,ix);tile.update(line=line,base=base)
   ok(tile['b'][0]==left and tile['b'][2]==a)
   tiles.append(tile)
   if b is not None:sizes.append(b-a)
   left=b
 ok(sorted(skip+[i for t in [addr]+tiles for i in t['ids']])==list(range(len(g))))
 ok(sum(t['mask'].histogram()[255] for t in [addr]+tiles)+(542 if skip else 0)==f['mask'].histogram()[255])
 return addr,tiles,round(median(sizes)),max(4,bounds[1][1]-bounds[0][3]+1)
if __name__=='__main__':
 for k,j in list(pairs)+[('w008',1)]:
  t,a,s,h=verse_parts(k,j)
  print(k,t['text'],[p['b'] for p in a],s,h)
  if (k,j) in pairs:
   f,idx=contact(k,j)
   print('partition',[(f['components'][i],len(f['cores'][i])) for i in (idx,-1)])
 print('MIGHTY',len(playing('w003')[1]))
