from pathlib import Path
p=Path('fit.py')
s=p.read_text()
s=s.replace('def grouping(register,full):','''def combined(im,f,g):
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
def grouping(register,full):''')
s=s.replace('groups=[grouping(register,full) for full in (False,True)]','groups=list(groups0(register,im))')
a=s.index(' fixed=');b=s.index(' ok(plans')
s=s[:a]+''' locked={'w014':3,'w023':3,'w057':1}.get(k)
 labels=v.labels(k)
 packs={j:v.pack(k,j) for j in (1,3) if j!=locked}
 plans=[];failure=[]
 for fixed in ([locked] if locked else [None,3,1]):
  top=651;bottom=1221
  if fixed:
   height=v.ht(labels[fixed-1])+v.ht(labels[fixed])+v.ledger(k)[fixed-1]+2
   if fixed==1:top+=height+max(30,v.ledger(k)[1]+2)
   else:bottom-=height+max(30,v.ledger(k)[1]+2)
  q={j:t for j,t in packs.items() if j!=fixed}
  for axis in sorted(set(list(range(334,551,6))+[497,535,420,402]),key=lambda x:abs(x-497)):
   x0=axis+24;x1=958;width=x1-x0
   pair=[(j,f(width)) for j,f in q.items()]
   if not all(a for j,a in pair):continue
   vg=v.ledger(k)[1]+2 if len(pair)>1 else 0
   sep=max(32,min(t['b'][1] for t in (register[0][0],register[1][0]))-labels[3]['b'][3]+2)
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
    a=playrows(k,hd,ts,86,axis-24,top+3,bottom-3,sp)
    if not a:continue
    score=abs(axis-497)*1.6+penalty+max(0,40-a['air'])+2*len(a['ends'])+7*(10-sp)
    plans.append((score,dict(axis=axis,top=top,bottom=bottom,play=a,spare=spare,learn=g,verses=pair,vg=vg,sep=sep,fixed=fixed)))
    break
   if plans and abs(axis-497)>min(x[0] for x in plans)/1.6:break
  if plans:break
'''+s[b:]
s=s.replace("max(b[2] for b in marks)<=p['axis']-23","max(b[2] for b in marks)<=p['axis']-21")
s=s.replace("b=list(pool.map(metric,order()))","b=list(pool.map(metric,sys.argv[1:] or order()))")
p.write_text(s)
