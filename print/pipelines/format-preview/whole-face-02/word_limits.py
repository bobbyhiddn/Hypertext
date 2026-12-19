"""Per-face evidence. Only coordinates, inputs, wording and conditional limits."""
from phrases import *
from reserves import reserve_extra
from remember import best
from registered import plan as check_inherited

def inspect_steps(blocks,z,f):
 # Independent test using two columns per unit instead of signed bit shifts.
 ranges=list(pairwise([0]+z['ends']))
 prev=None;clear=[]
 for ix,((i,j),gap,w) in enumerate(zip(ranges,z['gaps'],z['widths'])):
  x0=0;top={};bot={}
  for t,(wid,rows) in enumerate(blocks[i:j]):
   if t:x0+=gap
   for y,bits in rows.items():
    for u in range(wid):
     if bits & (1<<u):
      x=(u+x0)*2-round(w/f)
      top[x]=min(top.get(x,999),y);bot[x]=max(bot.get(x,-999),y+1)
   x0+=wid
  assert round(x0*f,3)==w and w<=878
  assert [-min(top.values()),max(bot.values())]==z['extents'][ix]
  if prev:
   overlap=max(edge-top.get(x+d,999) for x,edge in prev.items() for d in range(-9,10))
   air=round(z['steps'][ix-1]-f*overlap,4)
   assert air>=4
   clear.append(air)
  prev=bot
 return clear

def project(k,n,im,inputs):
 blocks,res,guard=inputs
 f=1+n/100;lim,take=space(k,im,False)
 if k in ('w006','w023'):
  lim,take,_=reserve_extra(k,im)
  z=four(k,n,lim)
 else:
  z=search(k,blocks,n,lim,include3=k not in ('w003','w004'))
  if z['spare']>=7 and len(z['text'])==3 and (max(z['widths'])>867 or z['gap']==5):
   alt=search(k,blocks,n,lim,include3=False)
   if alt['spare']>=4:z=alt
  z['gaps']=[z.pop('gap')]*len(z['text'])
  def retrieve(needed):
   return space(k,im,False)[1](needed)[0]
  take=retrieve
 assert ' '.join(z['text'])==content(k)
 z.update(air=inspect_steps(blocks,z,f),mode='forecast',source_issue=prior16[k]['cause'],
   clearance_rectangles=res,depth_guard=guard,needs_clean_source=True)
 if z['spare']>=0:
  ops=take(z['need'])
  a=654-2*(k=='w076')-sum(b-l for t,l,b,c in ops if b<=654)
  b=a+115+z['need']
  y=a+3+(b-a-z['height'])/2
  bases=[y+f*(z['heading_h']+z['extents'][0][0])+5]
  for step in z['steps']:bases.append(bases[-1]+step)
  assert bases[-1]+z['extents'][-1][1]*f<=b-2.999
  z.update(reclaim=ops,area=[a,b],heading_y=round(y,4),baselines=[round(t,4) for t in bases])
 return z

def measured(k,n,im):
 row=fixed90[k][str(n)]
 if k=='w013':
  z=best(n)
  state=z['space']-z['need']
  kw=dict(need=z['need'],available=z['space'],spare=state,widths=z['widths'],mode='intact',heading_h=height(z['heading']),
      text=[' '.join(content(k).split()[a:b]) for a,b in z['lines']],gaps=z['spacing'],choices=z['choices'])
  if state<0:return dict(kw,mode='short')
  return dict(kw,reclaim=z['cuts'],area=z['area'],heading_y=z['heading_y'],baselines=z['baseline'],air=z['verified']['row_gaps'])
 now=json.loads(json.dumps(check_inherited(k,n,im)))
 assert row==now,(k,n,[name for name in row if row[name]!=now.get(name)])
 prev=new.get(k,{}).get(str(n)) or plans[k][str(n)]
 dy=row['dy']
 lim=row['cap']
 # Extra spacing is a reserve only. The position in the earlier plan stays as measured.
 if k=='w057' and n==15:
  lim,_,_=reserve_extra(k,im)
 if row['room']==0 and n==20:
  # Test the centered OT header independently without changing the recorded cuts.
  assert k in ('w061','w085','w089')
  t=792 if k=='w089' else 791
  assert im.crop((426,786,611,t)).convert('L').getextrema()[0]>=141
  lim+=t-786-4
 f=1+n/100
 return dict(mode='intact',area=row['area'],widths=[round(w,4) for w in row['widths']],
      heading_h=height(prev.get('heading',prev.get('hero'))),heading_y=round(prev['heading_y']+dy,4),
      need=row['need'],available=lim,spare=lim-row['need'],reclaim=row['reclaim'],
      runs=[[*a[:-2],round(a[-2],5),round(a[-1]+dy,5)] for a in prev['dest']],
      audit=row['origin'],minimum_air=prev.get('air',4))

def go():
 out={}
 for k in sorted(fixed90):
  im=source(k);inputs=safeguards(k) if k in prior16 else None
  out[k]={}
  for n in (15,20):
   z=project(k,n,im,inputs) if inputs else measured(k,n,im)
   if z['spare']>=0:
    assert z['area'][1]-z['area'][0]==115+z['need'] and min(c[1] for c in z['reclaim'])>=623
    assert z['area'][0]+2.999<=z['heading_y']
    assert max(z['widths'])<=878.000001
   if 'text' in z:assert ' '.join(z['text'])==content(k)
   out[k][str(n)]=z
   if z['spare']<3 or k in ['w006','w023','w003','w004','w057']:print(k,n,z['mode'],z['spare'],z.get('text',''),flush=True)
 for m in ['15','20']:
  print(m,Counter(z[m]['mode'] for z in out.values()),[(k,z[m]['spare']) for k,z in out.items() if z[m]['spare']<0])
 save(here/'words.json',out)
if __name__=='__main__':go()
