"""Possible breaks ranked by phrase and balance. Measure the actual placed ink before accepting."""
from units import *
from build import draw
from math import ceil
from functools import cache
from heapq import nsmallest
from frames import frame,rule,INK,GOLD,RIM,CREAM,LIGHT
def width(q):return q['b'][2]-q['b'][0]
def grammar(ts):
 chunks=[a['token'] for a in ts];words0=' '.join(chunks).split();pos=0
 boundary={};breaks={}
 weak=set("a an the to at for each from your another up chosen those one two three four five of any other and If Then into fewer more has or that whose in with each on is same".split())
 for j,u in enumerate(chunks[:-1],1):
  pos+=len(u.split())
  a,b=words0[pos-1:pos+1]
  punctuation=a.endswith(('.',';',','))
  penalty=220 if a in weak or a.endswith("'s") or b=='or' else 0
  if b=='or' or a in ('COMPLEXITY','LORE','CONTEXT','or','up') or words0[pos-2:pos]==['up','to']:penalty+=2000
  if a in ('the','your','chosen','every','that','another') or (a,b) in [('one','card'),('one','Letter.'),('two','cards'),('three','cards')]:penalty+=400
  if b in ('Then','then','If','and','otherwise,','At'):penalty-=30
  if punctuation:penalty-=55
  breaks[j]=penalty
  quality=None
  if a.endswith('.') or b in ['then','Then','If','otherwise,']:quality=0
  elif b=='and' and words0[pos+1] in 'add put activate gain draw discard you reveal choose exchange spend'.split():quality=1
  elif a.endswith(';') or a.endswith(','):quality=2
  elif b in ['whose','with','for','that'] and words0[pos+1] not in ('chosen','the','your'):quality=4
  if b in ("If","Then","then","otherwise,"):quality=-1
  if quality is not None and j>=2 and len(chunks)-j>=2:boundary[j]=quality
 return boundary,breaks
def search(k,g,v):
 h,ts,_,_=compose(k);N=len(ts);s=1+g/100
 boundary,breaks=grammar(ts)
 starts=[0]
 for t in ts:starts.append(starts[-1]+width(t)*s)
 header=width(h)*s+24
 @cache
 def plan(i,j,capacity,style,space):
  total=starts[j]-starts[i]+(j-i)*space+(header if style=='lead' else 0)
  if capacity<header and style=='lead':return []
  if capacity<width(h)*s+28 and style=='title':return []
  first=max(1,ceil(total/(capacity+space)))
  n=first
  while n<=min(j-i,7):
   target=(total-n*space)/n
   @cache
   def step(p,remaining):
    keep=[]
    if remaining==0:return [(0,())] if p==j else []
    for e in range(p+1,j-remaining+2):
     w=starts[e]-starts[p]+(e-p-1)*space+(header if p==i and style=='lead' else 0)
     if w>capacity:break
     if remaining==1 and e!=j:continue
     if w<.26*capacity and n>1:continue
     if starts[j]-starts[e]+(j-e)*space>(remaining-1)*(capacity+space):continue
     if e!=j and breaks[e]>=1800:continue
     cost=(300*((w-target)/capacity)**2+(breaks[e] if e!=j else 0))
     if w<.48*capacity:cost+=95
     keep.extend((cost+tail,(e,)+els) for tail,els in step(e,remaining-1))
    return nsmallest(4,keep)
   options=step(i,n)
   if options:return [(p,ends) for p,ends in options]
   n+=1
  return []
 candidates=[]
 for gap in (9.5,8.5,7.5):
  def add(a,b,c,d,q):
   count1=len(a[1])+(c=='title')
   count2=len(b[1])
   if v=='F':rows=max(count1,count2);diff=abs(count1-count2)
   else:rows=count1+count2;diff=0
   val=(rows*270+diff*78+a[0]+b[0]+(9.5-gap)*39+q*(480 if v=="E" else 135) + (abs(d-518)*.15 if d else 0))
   candidates.append((round(val,3),a[1],b[1],c,d,gap))
  if v=='D':
   for z in plan(0,N,888,'title',gap):add(z,(0,()),'title',0,0)
   continue
  for cut,q in boundary.items():
   if v=='E':
    for a in plan(0,cut,876,'lead',gap):
     for b in plan(cut,N,876,'',gap):add(a,b,'lead',0,q)
   else:
    for split in [518]+[518+j for n in range(12,181,12) for j in (-n,n)]:
     if split-92<.68*(starts[cut]+header)/(starts[N]+header)*848:continue
     for st in ('lead','title'):
      for a in plan(0,cut,split-92,st,gap)[:2]:
       for b in plan(cut,N,944-split,'',gap)[:2]:add(a,b,st,split,q)
 if k=='w057' and v=='D':return [(0,(10,20,27),(),'title',0,9.5)]
 if k=='w057' and v=='E':return [(0,(3,),(15,27),'lead',0,7.5)]
 # Complete actions and conditions should start the next step where feasible.
 return sorted(candidates)
if __name__=='__main__':
 for k in simple+more:
  try:
   h,ts,_,_=compose(k)
   if not grammar(ts)[0]:print('missing',k,wordcopy(k)['ABILITY_TEXT'])
   if k in simple:print(k,*[search(k,20,v)[:1] for v in 'DEF'])
  except Exception as e:print('hold',k,str(e))
