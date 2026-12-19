"""Registered cases from the canonical ability lattice. Require matching strokes, case and role."""
from units import *
# Entries refer to substrings in the printed game text, never guesses at orphan marks.
# (destination index, contiguous substring, horizontal offset in target zone).
goals={
'w006': [[(2,'p',299),(14,'th',289)],[(5,'y',574),(18,'C',562)]],
'w010': [[(3,'p',286),(16,'L',287)]],
'w011': [[(4,'y',338),(16,'RE',329)]],
'w019': [[(16,'typ',263),(30,'b',293)]],
'w020': [[(1,'p',199),(16,'d',185)],[(27,'g',831),(39,'T',821)]],
'w028': [[(21,'g',549),(30,'d',551)]],
'w041': [[(22,'typ',547),(35,'th',560)]],
'w047': [[(23,'p',481),(33,'d',476)]],
'w052': [[(3,'p',256),(19,'i',250)]],
'w054': [],
'w072': [[(2,'p',251),(15,'d',251)],[(9,'p',660),(23,'d',651)]],
'w076': [[(5,'y',414),(18,'h',416)]],
'w088': [[(11,'p',675),(27,'f',675)]]}
@lru_cache(4)
def trouble(k):
 cc,h=scan(k)
 crosses=[i for i,((l,t,r,b),q,aa) in enumerate(cc) if sum(t<=v<b for v in rows[k]['centers'])>1]
 if k=='w052':
  crosses=[i for i,(b,_,_) in enumerate(cc) if tuple(b)==(250,694,270,720)]
 require(len(crosses)==len(goals[k]),k,'unexpected contacts')
 parts,lookup=assign(k,cc,set(crosses))
 return cc,h,crosses,parts,lookup
def candidates(k,idx,word,seed,tag,base):
 cc,h,cross,parts,lookup=trouble(k);a=disputed[k]['tokens']
 target=set(cc[idx][1]); x,t,r,b=cc[idx][0]
 res=[];query='i' if k=='w052' and word=='i' else word
 for i,j in lookup.items():
  if query not in a[j]:continue
  bb,q,f=cc[i]
  if len(q)<7 or bb[2]-bb[0]>r-x+3:continue
  if word=='i' and bb[3]-bb[1]>8:continue
  # Use actual donor position and integer translations only.
  dx=seed-bb[0];dy=base-sites(k)[j][2]
  for u in range(dx-4,dx+5):
   for v in range(dy-3,dy+4):
    mapped={(m+u,n+v) for m,n in q}
    if any(mapped&set(cc[ix][1]) for ix,_,_ in parts[tag]):continue
    hits=len(mapped&target);fraction=hits/len(q)
    if fraction<.8:continue
    res.append((2*hits-len(q),i,u,v,round(fraction,4),mapped))
 return sorted(res,key=lambda t:-t[0])[:20]
def best(k,ii):
 cc,h,cross,parts,lookup=trouble(k);ix=cross[ii]
 target=set(cc[ix][1])
 req=goals[k][ii];obs=[]
 for j,gl,x in req:
  require(gl in disputed[k]['tokens'][j])
  obs.append(candidates(k,ix,gl,x,j,sites(k)[j][2]))
 best=None
 for a in obs[0]:
  for b in obs[1]:
   union=a[-1]|b[-1];inter=target&union
   coverage=len(inter)/len(target);score=2*len(inter)/(len(union)+len(target))
   rec=[]
   for p,(j,gl,x) in zip([a,b],req):
    _,i,dx,dy,frac,_=p;l,t,_,_=bb=cc[i][0]
    rec.append([gl,j,list(bb),l+dx,t+dy])
   z=(min(score,coverage),score,coverage,rec)
   if best is None or z>best:best=z
 return best,[(len(t), (disputed[k]['tokens'][lookup[t[0][1]]],cc[t[0][1]][0],t[0][4]) if t else '') for t in obs]
if __name__=='__main__':
 for k in joins:
  for j,q in enumerate(goals[k]):
   z,stats=best(k,j)
   print(k,j,[round(y,3) for y in z[:3]] if z else '-',stats)
