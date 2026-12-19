"""Find one crossbar for all Words, retaining ARK and MIGHTY. Never optimize per card."""
from check_grid import *
import fit
def interval(k):
 try:
  im=v.master(k);hd,ts,_=ability(k)
  if not any(playrows(k,hd,ts,LEFT,AXIS-MARGIN,TOP+3,BOTTOM-3,s) for s in (10,9,8)):return k,None,None,'play'
  table=language(k,im)
  width=RIGHT-AXIS-MARGIN
  groups=[g for g in groups0(table,im) if g['width']<=width]
  if not groups:return k,None,None,'language width'
  q=[(stone_verse if (k,j)==('w008',1) else v.pack(k,j))(width) for j in (1,3)]
  if not all(q):return k,None,None,'verse width'
  gap=max(30,min(a['b'][1] for a in (table[0][0],table[1][0]))-v.labels(k)[3]['b'][3]+2)
  half=(gap+1)//2
  mn=TOP+half+v.ledger(k)[1]+2+sum(a['height'] for a in q)
  mx=BOTTOM-half-min(g['height'] for g in groups)
  return k,mn,mx,'interval' if mn<=mx else 'combined height'
 except Exception as e:return k,None,None,str(e)[:130]
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4) as pool: iv=list(pool.map(interval,W))
 write(D/'intervals.json',iv)
 bounds={k:(a,b) for k,a,b,_ in iv if a is not None}
 def fits(k,y):return k in bounds and bounds[k][0]<=y<=bounds[k][1]
 choices=[(sum(fits(k,y) for k in W),-abs(y-927),y) for y in range(875,1021) if all(fits(k,y) for k in ('w003','w020'))]
 print('MIGHTY, ARK:',bounds.get('w003'),bounds.get('w020'))
 print('best',sorted(choices,reverse=True)[:5])
 score,_,fixed=max(choices)
 print(Counter(z[-1][:18] for z in iv))
 s=(D/'assemble.py').read_text()
 assert s.count('497, 952, 21')==1
 (D/'shared.py').write_text(s.replace('497, 952, 21',f'497, {fixed}, 21'))

