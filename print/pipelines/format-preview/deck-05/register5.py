"""Inspect the sealed source lattice. Pin only known positions in the ability type."""
from pathlib import Path
import sys
BASE5=Path(__file__).resolve().parent
PRIOR4=BASE5.parent/'deck-04'
sys.path.insert(0,str(PRIOR4))
from fragments import *
import hover
from copy import deepcopy
require(digest(PRIOR4/'manifest.json').startswith('6d438bbaf295b51a'))
# (source word, position of intact component from left, character index in source word)
# The character and destination indices come from fragments.goals.
expect5={
 'w006': [[(5,0,0),(3,0,0)],[(2,2,3),(0,0,0)]],
 'w010': [[(24,0,0),(0,0,0)]],
 'w020': [[(13,3,3),(15,2,2)]],
 'w041': [[(3,0,0),(29,1,1)]],
 'w047': [[(28,0,0),(27,2,2)]],
 'w072': [[(25,0,0),(24,2,2)],[(25,0,0),(24,2,2)]],
 'w076': [[(11,3,3),(13,1,1)]],
 'w088': [[(3,2,2),(29,1,1)]]}
hard5=['w011','w019','w020','w028']
local5=[k for k in joins if k not in hard5]
def certify(cc,skip,plans,proof):
 for (contact,items),rec in zip(plans,proof,strict=True):
  ix,=[i for i in skip if list(cc[i][0])==contact]
  pts=set(cc[ix][1]);used=set()
  for (s,j,b,x,y),m in zip(items,rec['matches'],strict=True):
   require(list(m['source'])==b and m['glyph']==s and m['token']==j)
   i,=[a for a,z in enumerate(cc) if list(z[0])==b]
   mapped={(u+x-b[0],v+y-b[1]) for u,v in cc[i][1]}
   require(i not in skip and len(mapped&pts)*100>=80*len(mapped))
   used.update(mapped)
  hits=len(used&pts)
  require(100*hits>=87*len(pts) and 200*hits>=87*(len(pts)+len(used)),rec)
def registry(k):
 cc,h,targets,parts,lut=trouble(k)
 tokens=disputed[k]['tokens']
 require(' '.join(tokens)==wordcopy(k)['ABILITY_TEXT'] and len(tokens)==len(sites(k)))
 plans=[];ledger=[]
 for n,pair in enumerate(expect5.get(k,[])):
  result=best(k,n)[0];require(result and result[0]>=.87)
  p=result[-1]
  for (gl,w,bb,x,y),(src,ix,c),(j,g,seed) in zip(p,pair,goals[k][n],strict=True):
   i=sorted(t for t,_,_ in parts[src])[ix]
   require(list(cc[i][0])==bb and lut[i]==src and (gl,w)==(g,j),k,gl,src,bb)
   require(tokens[src][c:c+len(g)]==g and g in tokens[j] and abs(x-seed)<=4)
   ledger.append([g,src,tokens[src],c,w,tokens[w],bb])
  plans.append([list(cc[targets[n]][0]),p])
 omit,don,proof=same_role(cc,plans)
 certify(cc,omit,plans,proof)
 return dict(heading=h['digest'],source=edition[k]['source_sha256'],ability=tokens,
             plans=plans,ledger=ledger,measurements=proof)
def pins5():
 return {k:registry(k) for k in joins}
if __name__=='__main__':
 evidence=pins5()
 require(len(local5)==9 and sum(len(e['plans']) for e in evidence.values())==10)
 with (BASE5/'in-card.json').open('x') as f:json.dump(evidence,f,sort_keys=True,indent=1)
 print(digest(BASE5/'in-card.json'),len(evidence))
