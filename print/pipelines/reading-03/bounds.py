"""Validate an uncropped comparison against every recorded source and destination."""
from hands import *
import math
from collections import defaultdict
def validate():
 stats=defaultdict(list)
 views={'w-play':(390,650),'w-lower':(465,1050),'l-play':(144,384),'l-lower':(450,790)}
 def inspect(key,bounds,k,c):
  x,y,X,Y=bounds
  need(0<=x<X<=1024 and 0<=y<Y<=1536,key,bounds)
  # Native to the centred 689 by 1034 print frame plus filter allowance
  lo=math.floor(8+y*1034/1536)-3
  hi=math.ceil(8+Y*1034/1536)+3
  a,b=views[key]
  need(a<=lo<hi<=b,k,c,key,(lo,hi))
  stats[key]+=[lo,hi]
 total=0
 for c,rows in case.items():
  for k,r in rows.items():
   p=F/r['source']/(r['stem']+'.json')
   need(sha(p)==r['ledger'])
   z=load(p)
   need(z['card']==k and z['layout']==c[0] and z['gain']==int(c[1:]))
   if k.startswith('l'):
    for key,view in [('rewards','l-play'),('diagram','l-lower')]:
     need(z[key])
     for reg in z[key]:
      for name in ['src','dst']:inspect(view,reg[name],k,c)
   else:
    tiles=z.get('records',z.get('tiles'))
    need(tiles and z['fields'])
    for line in tiles:
     for q in line:
      for name in ['original','placed']:inspect('w-play',q[name],k,c)
    for reg in z['fields']:
     for name in ['src','dst']:inspect('w-lower',reg[name],k,c)
    def scan(obj):
     if isinstance(obj,dict):
      for name,v in obj.items():
       if name in ('window','bullet') and type(v)==list and len(v)==4:inspect('w-lower',v,k,c)
       else:scan(v)
     elif isinstance(obj,list):
      for v in obj:scan(v)
    scan(z.get('fixed',z.get('three_facts')))
   total+=1
 need(total==720 and len(stats)==4)
 summary={s:dict(view=views[s],extent=[min(v),max(v)],count=len(v)//2) for s,v in stats.items()}
 print(total,summary)
 return summary
if __name__=='__main__':save(D/'views.json',json.loads(json.dumps(validate())))
