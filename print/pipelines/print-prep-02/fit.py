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
 pick=sorted((abs(j/len(ends)-.49)*60-(35 if ts[end-1]['token'][-1] in '.;:?!' else 0),j) for j,end in enumerate(ends[:-1],1))
 split=pick[0][1] if spare>=23 and len(ends)>3 else 0
 extra=min(30,spare//2+9) if split else 0
 spare-=extra
 # Keep short instructions together. Distribute surplus above and below.
 step=min(18,spare/(len(ends)-1))
 pad=round((spare-step*(len(ends)-1))*.47)
 yy=[b+(pad+round(step*(j-1))+(extra if split and j>split else 0) if j else 0) for j,b in enumerate(bases)]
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
def flow(k):
 im=v.master(k);hd,ts,contacts=ability(k)
 register=language(k,im)
 groups=list(groups0(register,im))
 locked={'w014':3,'w023':3,'w057':1}.get(k)
 labels=v.labels(k)
 packs={j:(stone_verse if k=='w008' and j==1 else v.pack(k,j)) for j in (1,3) if j!=locked}
 plans=[];failure=[]
 for fixed in ([locked] if locked else [None,3,1]):
  top=650;bottom=1222
  if fixed:
   height=v.ht(labels[fixed-1])+v.ht(labels[fixed])+v.ledger(k)[fixed-1]+2
   if fixed==1:top+=height+max(28,v.ledger(k)[1]+2)
   else:bottom-=height+max(28,v.ledger(k)[1]+2)
  band_gap=max(30,min(t['b'][1] for t in (register[0][0],register[1][0]))-labels[3]['b'][3]+2)
  if fixed==3 and band_gap>max(28,v.ledger(k)[1]+2):
   bottom-=band_gap-max(28,v.ledger(k)[1]+2)
  q={j:t for j,t in packs.items() if j!=fixed}
  tight=k in ("w006","w008","w014")
  lo,margin,bound=(81,21,960) if tight else (86,24,958)
  for axis in sorted(set(list(range(334,551,6))+[497,499,501,503,505,522,523,535,420,402]),key=lambda x:abs(x-497)):
   x0=axis+margin;x1=bound;width=x1-x0
   pair=[(j,f(width)) for j,f in q.items()]
   if not all(a for j,a in pair):continue
   vg=v.ledger(k)[1]+2 if len(pair)>1 else 0
   sep=min(band_gap,max(28,v.ledger(k)[1]+2)) if fixed==3 else band_gap
   need=sum(a['height'] for j,a in pair)+vg+sep
   options=[]
   for g in groups:
    spare=bottom-top-need-g['height']
    failure.append((min(width-g['width'],spare),axis,width-g['width'],spare,fixed or 0))
    if spare<0 or g['width']>width:continue
    options.append((max(0,22-spare)*2+18*g['full']+18*g['compact'],spare,g))
   if not options:continue
   penalty,spare,g=min(options,key=lambda x:x[0])
   for sp in (10,9,8):
    a=playrows(k,hd,ts,lo,axis-margin,top+3,bottom-3,sp)
    if not a:continue
    score=abs(axis-497)*1.6+penalty+max(0,40-a['air'])+2*len(a['ends'])+7*(10-sp)
    plans.append((score,dict(axis=axis,lo=lo,margin=margin,bound=bound,top=top,bottom=bottom,play=a,spare=spare,learn=g,verses=pair,vg=vg,sep=sep,fixed=fixed)))
    break
   if plans and abs(axis-497)>min(x[0] for x in plans)/1.6:break
  if plans:break
 ok(plans,k,'fit',max(failure,default=None),[g['height'] for g in groups],[g['width'] for g in groups])
 return min(plans,key=lambda x:x[0])[1]
def metric(k):
 try:
  p=flow(k)
  rec,gaps,marks=c.draw(v.master(k).copy(),p['play']['layout'],20)
  safe_breaks(rec)
  ok(min(gaps)>=4 and marks[-1][3]<=p['bottom'] and max(b[2] for b in marks)<=p['axis']-20,'ink')
  return dict(k=k,axis=p['axis'],air=p['play']['air'],gap=min(gaps),spare=p['spare'],full=p['learn']['full'],lines=len(rec),bars=p['fixed'],w=widths(p['play']['layout'][0][i][0] for i in [0]),ok=True)
 except Exception as e:
  return dict(k=k,error=repr(e)[:168],ok=False)
def order():
 s=read(D/'scan.json')
 first=['w008','w006','w090','w014','w023','w057','w025','w011','w013']
 return first+[q['id'] for q in sorted(s,key=lambda r:-r['chars']) if q['id'] not in K+first]
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4) as pool:b=list(pool.map(metric,sys.argv[1:] or order()))
 write(D/'geometry.json',b)
 print('passed',sum(q['ok'] for q in b),len(b),'axis',Counter(q.get('axis') for q in b))
 print([(q['k'],q['error']) for q in b if not q['ok']][:26])
