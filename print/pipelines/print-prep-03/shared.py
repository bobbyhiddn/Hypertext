"""Build a clean experimental renderer with one geometry and no escape to proof 02."""
from pathlib import Path
import shutil
D=Path(__file__).resolve().parent
P=D.parent/'print-prep-02'
def change(text,old,new):
 if text.count(old)!=1: raise ValueError(old)
 return text.replace(old,new)
for f in ['inventory.py','ink_runs.py','clearance.py','render.py']:
 shutil.copyfile(P/f,D/f)
s=(P/'fit.py').read_text()
s=s[:s.index('def flow(k):')]
s=s[:s.index(' pick=sorted(')]+''' # No decorative rule inside any ability. Only separate complete sentences.
 boundaries=[j for j,i in enumerate(ends[:-1],1) if ts[i-1]["token"].endswith((".","!","?"))]
 split=0
 extra=min(14,spare//(len(boundaries)+1)) if boundaries else 0
 spare-=extra*len(boundaries)
'''+s[s.index(' # Keep short instructions'):]
s=change(s,'(extra if split and j>split else 0)','extra*sum(b<j for b in boundaries)')
s+='''# These are whole-deck constants. No card may adjust them.
AXIS, CROSS, MARGIN, LEFT, RIGHT, TOP, BOTTOM = 497, 959, 21, 81, 960, 650, 1222
def flow(k):
 im=v.master(k);hd,ts,_=ability(k)
 a=next((z for sp in (10,9,8) if (z:=playrows(k,hd,ts,LEFT,AXIS-MARGIN,TOP+3,BOTTOM-3,sp))),None)
 ok(a is not None,k,"ability width or height")
 register=language(k,im)
 width=RIGHT-AXIS-MARGIN
 vv=[]
 for j in (1,3):
  pack=stone_verse if (k,j)==("w008",1) else v.pack(k,j)
  f=pack(width)
  ok(f,k,"verse width",j)
  vv.append((j,f))
 vg=v.ledger(k)[1]+2
 between=max(30,min(t["b"][1] for t in (register[0][0],register[1][0]))-v.labels(k)[3]["b"][3]+2)
 sep=between+(between%2)
 vs=CROSS-sep//2-TOP-sum(q["height"] for j,q in vv)-vg
 allg=list(groups0(register,im))
 groups=[g for g in allg if g["width"]<=width]
 ok(groups,k,"notes width",min(g["width"] for g in allg)-width)
 vals=[(BOTTOM-CROSS-sep//2-g["height"],g) for g in groups]
 fits=[(sp,g) for sp,g in vals if sp>=0]
 ok(vs>=0 and fits,k,"verse and notes extra height",vs,max(x[0] for x in vals))
 fs,g=min(fits,key=lambda x:(not x[1]["full"],x[1]["compact"],-x[0]))
 return dict(axis=AXIS,lo=LEFT,margin=MARGIN,bound=RIGHT,top=TOP,bottom=BOTTOM,play=a,spare=vs+fs,vshare=vs,fshare=fs,learn=g,verses=vv,vg=vg,sep=sep,fixed=None)

def order():return W[:]
'''
(D/'fit.py').write_text(s)
s=(P/'place.py').read_text()
s=change(s,"if k=='w008':","if k in ('w004','w008'):")
s=s[:s.index(" if play['split']:")]+""" ok(play['split']==0 and plan['fixed'] is None)
"""+s[s.index(" def put(f,"):]
s=s[:s.index(' if fixed:')]+s[s.index(" left=ax+plan"):]
s=change(s,"spare=plan['spare'];fshare=min(round(spare*.38),len(g['g'])*4)","spare=plan['spare'];fshare=plan['fshare']")
s=change(s,"c.split(pen,left+14,right-14,y+plan['vg']//2);y+=plan['vg']","y+=plan['vg']")
s=change(s,"cross=y+plan['sep']//2","cross=y+plan['sep']//2;ok(cross==CROSS and ax==AXIS,k,'panel drift')")
(D/'place.py').write_text(s)
s=(P/'edition.py').read_text().replace('from pilots import four','').replace('q=Path(tmp);four(q)','q=Path(tmp)')
s=s[:s.index('def sample(')]+s[s.index('def build('):]
s=change(s,' if k in K:out,tr,z=sample(k,q)\n elif k in W:', ' if k in W:')
s=change(s,"if path=='trim' and inventory[k]['proof']:","if path=='trim' and k in L and inventory[k]['proof']:")
s=change(s,"or order()+K+L+","or order()+L+")
(D/'edition.py').write_text(s)

