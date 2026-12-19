"""Deterministic scoring at fixed sizes. Lengths are native pixels, boxes half open."""
from ink_runs import *
from functools import cache
from math import ceil
from integrity import safe_breaks
S=1.2
def widths(items):return max(v.width(z) for z in items)
def playrows(k,hd,ts,x0,x1,y0,y1,sp):
 width=x1-x0
 @cache
 def best(i):
  if i==len(ts):return 0,[]
  opts=[]
  for j in range(i+1,len(ts)+1):
   row=ts[i:j];used=c.stretch(row,S,sp)
   if used>width-2:break
   tail=best(j)
   if tail is None:continue
   word=row[-1]['token'].split()[-1]
   if j<len(ts) and (ts[j]["token"].split()[0]=="or" or word in ("COMPLEXITY","LORE","CONTEXT","or","up") or (j>=2 and ts[j-2]["token"]=="up" and word=="to")):continue
   cost=(width-used)**2*.017+1750
   if word[-1] in ';.:?!':cost-=490
   if j<len(ts):
    if word in ('a','an','the','each','that','If','from','of','to','your','one','chosen','other','those','any'):cost+=750
    if word+' '+ts[j]['token'].split()[0] in ('card type','Chapter Lot','one Letter','your hand','two cards','each other','those cards'):cost+=750
   if j==len(ts) and len(row)==1 and used<.39*width:cost+=2800
   opts.append((tail[0]+cost,[j]+tail[1]))
  return min(opts) if opts else None
 b=best(0)
 if not b:return
 cost,ends=b
 if len(ends)<2:return
 rows=[c.line([hd],(x0+x1-c.stretch([hd],S,0))/2,0,0,S)]
 rows.extend(c.line(ts[p:q],x0+1,0,sp,S) for p,q in pairwise([0]+ends))
 prof=[deck5.profile5(row,20) for row in rows]
 def high(q):return min(a for a,b in q.values())
 def low(q):return max(b for a,b in q.values())
 bases=[y0-high(prof[0])]
 for n,(a,z) in enumerate(pairwise(prof)):
  step=max(low(a)-high(z)+(18 if n==0 else 5),deck5.pitch5(a,z,7))
  bases.append(bases[-1]+step)
 spare=y1-bases[-1]-low(prof[-1])
 if spare<0:return
 # No decorative rule inside any ability. Only separate complete sentences.
 boundaries=[j for j,i in enumerate(ends[:-1],1) if ts[i-1]["token"].endswith((".","!","?"))]
 split=0
 extra=min(14,spare//(len(boundaries)+1)) if boundaries else 0
 spare-=extra*len(boundaries)
 # Keep short instructions together. Distribute surplus above and below.
 step=min(18,spare/(len(ends)-1))
 pad=round((spare-step*(len(ends)-1))*.47)
 yy=[b+(pad+round(step*(j-1))+extra*sum(b<j for b in boundaries) if j else 0) for j,b in enumerate(bases)]
 layout=[[(a,x,round(y+t,4)) for a,x,y in row] for row,t in zip(rows,yy)]
 return dict(layout=layout,split=split,space=sp,ends=ends,air=spare,score=cost)
def language(k,im):
 A,B=[bands(k,im,i)[0] for i in [0,1]]
 m=Image.new('L',im.size)
 for a in A[:2]:m.paste(ImageChops.lighter(m.crop(a['b']),a['mask']),a['b'])
 rect=m.getbbox()
 pts=[(x,y) for x in range(rect[0],rect[2]) for y in range(rect[1],rect[3]) if m.getpixel((x,y))]
 orig=v.asset(im,dict(bb=rect,reg=A[0]['reg'],cores=[pts],role='heading01',text='HEBREW/ARAMAIC'),[0])
 return A,B,orig
def combined(im,f,g):
 # Join neighboring reference runs without changing a single kern.
 ok(g['b'][0]>f['b'][2] and abs(g['b'][1]-f['b'][1])<7)
 src=v.getbb([f['b'],g['b']]);pts=[]
 for q in (f,g):
  x,y=q['b'][:2]
  pts.extend((x+i%q['mask'].width,y+i//q['mask'].width) for i,p in enumerate(q['mask'].tobytes()) if p)
 zz=v.asset(im,dict(bb=src,reg=f['reg'],cores=[pts],role=f['role']+'+'+g['role'],text=f['text']+' '+g['text']),[0])
 ok(zz['mask'].histogram()[255]==sum(q['mask'].histogram()[255] for q in [f,g]))
 return zz
def groups0(register,im):
 A,B,H=register
 for compact in (False,True):
  vals=[]
  for i,u in enumerate([A,B]):
   seq=u[:]
   if compact and len(u)>=7-i and u[-2]['b'][2]<u[-1]['b'][0] and abs(u[-1]['b'][1]-u[-2]['b'][1])<7:
    seq[-2:]=[combined(im,*u[-2:])]
   vals.append(seq)
  for full in (False,True):
   g=grouping((*vals,H),full)
   g['compact']=compact
   yield g
def grouping(register,full):
 A,B,whole=register
 left=[whole] if full else A[:2]
 rows=[(left,B[:1])]+[([A[2+i]] if 2+i<len(A) else [],[B[1+i]] if 1+i<len(B) else []) for i in range(max(len(A)-2,len(B)-1))]
 def heights(ll):return sum(v.ht(a) for a in ll)+5*(len(ll)-1) if ll else 0
 ht=[max(heights(a),heights(b)) for a,b in rows]
 gap=[]
 for i,(r,t) in enumerate(pairwise(rows)):
  need=[6 if i<3 else 5]
  for a,b in zip(r,t):
   if a and b:
    d=b[0]['b'][1]-max(z['b'][3] for z in a)
    if i>=3 and d>0:d=max(d,5)
    need.append(d+2)
  if i>=3:
   # Keep diagonally adjacent reference lists distinguishable.
   if any("+" in q['role'] for row0 in (r,t) for side in row0 for q in side):need.append(10)
  gap.append(max(need))
 width=max(sum(widths(j) for j in row if j)+(15 if all(row) else 0) for row in rows)
 return dict(rows=rows,h=ht,g=gap,height=sum(ht)+sum(gap),width=width,full=full)
# These are whole-deck constants. No card may adjust them.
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
