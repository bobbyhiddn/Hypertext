"""Non-destructive width estimates from projections. Never separate or reuse joined ink."""
from fixed import *
from itertools import combinations
# Observed line endings read on the original 1024px artwork. Token numbers, one based.
breaks={3:(12,27),4:(18,35),6:(11,23),10:(14,27),11:(13,26),19:(14,28),
 20:(15,29),23:(11,23),28:(13,26),41:(15,29),47:(16,33),52:(16,32),54:(13,29),
 72:(14,28),76:(13,27),88:(17,33)}
def measure(k):
 im=get(k,True);d,p,units=read_lines(k,im)
 centers=d['centers'];ends=breaks[int(k[1:])]
 tokens=content(k).split();sites=[];widths=[]
 assert len(centers)==3 and k in plans
 for ix,(center,i,j) in enumerate(zip(centers,[0,*ends],[*ends,len(tokens)])):
  # Measure central ink coverage only. Neither descenders nor diacritics are assigned.
  x=91 if ix==2 else 71
  a=im.crop((x,center-8,944 if ix==2 else 965,center+11)).getchannel('R')
  pp=a.point(lambda v:255 if v<146 else 0).getprojection()[0]
  first=pp.index(1);stop=len(pp)-pp[::-1].index(1)
  gaps=sorted([(v+x,u+x) for v,u in spans([not p for p in pp]) if v>first and u<stop],
               key=lambda pair:pair[0]-pair[1])
  selected=sorted(gaps[:j-i-1])
  assert len(selected)==j-i-1
  boxes=[(l,r) for l,r in zip([first+x]+[r for l,r in selected],[l for l,r in selected]+[stop+x])]
  widths.extend([r-l for l,r in boxes]);sites.append([center,boxes])
  if __name__=='__main__' and (min(r-l for l,r in selected)<5 or (len(gaps)>=j-i and gaps[j-i-1][1]-gaps[j-i-1][0]>=5)):
   print('check',k,ix,[(word,l,r) for word,(l,r) in zip(tokens[i:j],boxes)])
 # A bounding envelope from unambiguous components at the outer and inner baselines.
 # Use a full ascender and a full descender on every projected line, plus a guard.
 bases=[r['base'] for r in d['rows']]
 # Bounds for letters whose bases are known from the isolated, same-line strokes.
 samples=[(b-top,bot-b) for center,b,u in zip(centers,bases,units) for l,top,r,bot in u
     if top<=center<bot and center-19<=top and bot<=center+19 and bot-top>=11]
 ascent=max(a for a,b in samples);descent=max(b for a,b in samples)
 h=ascent+max(6,descent)+1
 height0=height(topbox(im))
 tight=space(k,im,False)[0]
 return dict(tokens=tokens,widths=widths,sites=sites,bases=bases,height=h,header=height0,capacity=tight,
             cause=plans[k]['15']['reason'],source=cards[k]['source_sha256'])
def options(m,n):
 tokens=m['tokens'];w=m['widths'];f=1+n/100
 @lru_cache(None)
 def length(i,j):
  # Six pixels between words plus one native pixel per word and two at each end for
  # uncertainty in the extremities. This is a forecast of line lengths, not cut positions.
  return round((sum(w[i:j])+6*(j-i-1)+j-i+4)*f,2)
 @lru_cache(None)
 def solve(i,lines):
  if lines==0:return (0,[]) if i==len(w) else None
  best=None
  for j in range(i+1,len(w)+2-lines):
   width=length(i,j)
   if width>878:break
   if width<310:continue
   rest=solve(j,lines-1)
   if rest is None:continue
   if j<len(tokens) and tokens[0] in ('Choose','Name') and (tokens[j-1] in ('LORE','COMPLEXITY','CONTEXT','or') or tokens[j]=='or'):continue
   penalty=(878-width)**2
   if tokens[j-1] in {'a','another','the','of','to','from','your','or','those','that','up','any','one'}:penalty+=22000
   if tokens[j-1][-1] in '.,;':penalty-=12000
   trial=(penalty+rest[0],[(i,j,width)]+rest[1])
   if best is None or trial<best:best=trial
  return best
 count,answer=next((a,solve(0,a)) for a in range(3,7) if solve(0,a) is not None)
 rows=answer[1]
 assert [t for i,j,width in rows for t in tokens[i:j]]==tokens
 demand=math.ceil((m['header']+count*m['height'])*f+4*(count-1)+11-115)
 return dict(ends=[j for i,j,v in rows],widths=[v for i,j,v in rows],
  text=[' '.join(tokens[i:j]) for i,j,v in rows],need=demand,spare=m['capacity']-demand,
  upper_height_limit=round(((115+m['capacity']-4*(count-1)-11)/f-m['header'])/count,2))
if __name__=='__main__':
 allplans={}
 for idx in breaks:
  k=f'w{idx:03}';z=measure(k)
  z['projections']={str(n):options(z,n) for n in (15,20)}
  print(k,z['height'],z['header'],z['capacity'],[(n,len(q['ends']),q['spare'],q['upper_height_limit']) for n,q in z['projections'].items()])
  if idx in (3,4):print(z['projections']['15']['text'])
  allplans[k]=z
 (parent/'unresolved.json').write_text(json.dumps(allplans,indent=1))

