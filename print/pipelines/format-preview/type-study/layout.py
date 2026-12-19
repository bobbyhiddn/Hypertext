"""Experimental typography only. All coordinates are in the 750 x 1050 Christmas crop."""
from gauge import *
from PIL import ImageOps
import math
metrics=json.loads((dest/'checks/measure.json').read_text())
navy='#171d35';ink='#151a2c';ivory='#fff3d8';gold='#b67f43';pale='#ffdfaa';copper='#8a522e'
@lru_cache(None)
def bounds(s):
 t=ctx.text_extents(s)
 return (t.x_bearing,t.y_bearing,t.x_bearing+t.width,t.y_bearing+t.height)
def wrap(s,h):
 words=s.split(' ');mw=606;badge=88
 # Break complete words. Prefer a sentence break and avoid leaving a single word on the last line.
 @lru_cache(None)
 def best(i):
  if i==len(words):return (0,0,[])
  best_so_far=None
  for j in range(i+1,len(words)+1):
   line=' '.join(words[i:j]);width=advance(line)*h/X+(badge if not i else 0)
   if width>mw:break
   n,loss,ls=best(j)
   score=(mw-width)**2 * (.6 if j==len(words) else 1)
   if j==len(words) and width<.45*mw:score+=20000
   if line.endswith(('.',';')):score-=3800
   elif line.endswith(','):score-=1500
   elif words[j-1].lower() in ('a','the','to','of','that','with','or','and','in','from','by','then','your','up','at','one','two','three','four'):score+=3300
   b=n+1,score+loss,[line]+ls
   if best_so_far is None or b[:2]<best_so_far[:2]:best_so_far=b
  assert best_so_far
  return best_so_far
 return best(0)[2]
def cuts(im,k,need):
 # Never cut artwork or other type. First use generous blank gaps in the verses, then thin the rules.
 adj=2 if k=='w076' else 0
 choices=[]
 for a,b,v in metrics[k]['gaps']:
  if 557<=a and b<=704:choices.append([a,b,v,0,0])
 for a,b in ((616+adj,623+adj),(705+adj,712+adj)):
  choices.append([a,b,7,0,1])
 for a,b in [(558,564),(647,653),(979,990)]:
  if any(x<b and y>a for x,y,*_ in choices):continue
  sl=im.crop((82,a,672,b)).convert('L')
  opts=runs([sl.crop((0,j,sl.width,j+1)).getextrema()[0]>=112 for j in range(b-a)])
  if opts:
   lo,hi=max(opts,key=lambda p:p[1]-p[0])
   if hi-lo>4:choices.append([a+lo,a+hi,hi-lo-4,0,2])
 for i in range(need):
  ok=[o for o in choices if o[2]>o[3]]
  if not ok:return None
  c=min(ok,key=lambda o:(o[4],o[3]/o[2],-o[2]));c[3]+=1
 result=[]
 for a,b,maxn,n,prio in sorted(choices):
  if n:
   mid=a+(b-a-n)//2
   result.append([mid,mid+n])
 return result
def rect(x,y,w,h,color):return ['r',x,y,w,h,color]
def image(x,y,w,h,dx,dy):return ['i',x,y,w,h,dx,dy]
def label(s,x,y,ht,color,center=True,cap=True):
 # y denotes baseline. In Word body, ht is x-height. For capitals ht is H-height.
 q=ht/(CAP if cap else X)
 return ['t',s,round(x-advance(s)*q/2 if center else x,4),round(y,4),round(q,9),color]
def edges(t):
 _,s,x,y,q,_=t
 a,b,c,d=bounds(s)
 return [x+q*a,y+q*b,x+q*c,y+q*d]
def word(k,f,im):
 m=metrics[k];h=m['h']*f
 s=ref[k]['body']
 lines=wrap(s,h)
 assert ' '.join(lines)==s
 a,b=434,538
 q=h/X
 glyph_top=max(14,-bounds(lines[0])[1]*q)
 glyph_end=max(0,bounds(lines[-1])[3]*q)
 for pitch in [2.20,2.18,2.16,2.14,2.12,2.10]:
  step=h*pitch
  full=glyph_top+glyph_end+(len(lines)-1)*step
  need=max(0,ceil(full+16)-(b-a))
  omitted=cuts(im,k,need)
  if omitted is not None:break
 if omitted is None:
  raise ValueError((k,f,need,lines))
 end=b+need
 # Keep all untouched portions of the original in their native scale.
 ops=[];start=b;shift=need
 for lo,hi in omitted:
  assert hi>lo>=start
  ops.append(image(62,start,634,lo-start,62,start+shift))
  start=hi;shift-=hi-lo
 assert shift==0
 # Paper panel with a dark inset, gold hairline and run-in heading.
 ops+=[rect(62,a,634,end-a,navy),rect(64,a+2,630,end-a-4,gold),rect(65,a+3,628,end-a-6,ivory)]
 y=a+(end-a-full)/2+glyph_top
 ops+=[rect(75,y-17,81,22,navy),label('ABILITY',115.5,y+.1,15.8,ivory)]
 body=[]
 for i,line in enumerate(lines):
  body.append(label(line,164 if not i else 76,y+step*i,h,ink,False,False))
 ops+=body
 boxes=[edges(t) for t in body]
 assert min(l for l,t,r,bm in boxes)>=75.3 and max(r for l,t,r,bm in boxes)<=683,(k,boxes)
 assert boxes[0][1]>=a+7.8 and boxes[-1][3]<=end-7.8
 lineclear=min(v[1]-u[3] for u,v in zip(boxes,boxes[1:]))
 assert lineclear>=2.8,(k,lineclear)
 return {'op':ops,'lines':len(lines),'extra':need,'clear':round(lineclear,3),'step':round(step,3),'base':m['h'],'target':round(h,3),'cuts':omitted,'bounds':[a,end]}
def band_caps(im):
 inv=ImageOps.invert(im)
 def caps(a,b):
  heights=[v-y for x,y,u,v,n in components(inv,132,a,621,b,122) if v-y>14 and u-x>3 and x>132 and u<621 and y>a and v<b]
  assert len(heights)>=10
  return median(heights)
 return caps(215,277),caps(273,323)
def test_words():
 for f in (1.15,1.2):
  records={};failed=[]
  for k in cards:
   if k[0]!='w':continue
   try:records[k]=word(k,f,trim(k))
   except Exception as e:failed.append(str(e))
  print(f,len(records),'failed',failed,'lines',Counter(v['lines'] for v in records.values()),'clear',min(v['clear'] for v in records.values()),'cuts',Counter(v['extra'] for v in records.values()))
  for k in ['w003','w004','w006','w023','w038','w065']:
   if k in records:print(k,records[k]['cuts'],[x[1] for x in records[k]['op'] if x[0]=='t'])
if __name__=='__main__':test_words()

icons=Image.new('RGB',(1200,1740),ivory)
_used={}
def symbol(im,x,y,w,h,dx,dy):
 # One atlas of original slot ink from all 25 illustrated Lot diagrams, at native resolution.
 mask=im.crop((x,y,x+w,y+h)).convert('L').point(lambda p:max(0,min(255,round((171-p)*255/135))))
 key=hashlib.sha256(mask.tobytes()).hexdigest()
 if key not in _used:
  n=len(_used);ax=(n%12)*100+1;ay=(n//12)*65+1
  if w>100:ax=2;ay=1632
  assert ax+w<=icons.width and ay+h<=icons.height
  _used[key]=(ax,ay)
  icons.paste(navy,(ax,ay,ax+w,ay+h),mask)
 return ['s',*_used[key],w,h,int(dx),int(dy)]
def lot(k,f,im):
 vals=ref[k]['stats']
 labels=metrics[k]['labels']
 orig=band_caps(im);n=lots[k]['cards']
 chapter,portion=orig[0]*f,orig[1]*f
 # Keep the ribbon tails and both monetary values in their original order.
 ops=[rect(105,210,545,125,navy),rect(108,213,539,119,gold),rect(110,215,535,115,navy)]
 rewards=[label(f'CHAPTER VALUE: {vals[0]} POINTS',377.5,264,chapter,ivory),
          label(f'PORTION VALUE: {vals[1]}/{vals[2]} LETTERS',377.5,309,portion,pale)]
 assert all(117<edges(x)[0] and edges(x)[2]<638 for x in rewards),(k,rewards)
 assert edges(rewards[1])[1]-edges(rewards[0])[3]>10
 ops+=rewards
 tagged=[]
 def add_name(index,x,y,left,right):
  name,h,_,count=labels[index]
  t=label(name,x,y,h*f,ink)
  l,top,r,b=edges(t)
  assert l>=left and r<=right and b<739,(k,t,left,right,l,r)
  tagged.append(t);ops.append(t)
 if lots[k]['recipe']['kind']=='groups':
  # The empty slots, connectors and braces are part of the rule and stay in the print.
  y1,y2,x1,x2,split={
    'l001':(702,739,327,605,532),'l015':(700,737,276,558,452),
    'l016':(655,696,244,515,373),'l026':(627,656,330,601,553),
    'l030':(614,652,257,522,399)}[k]
  if k=='l026':
   ops+=[rect(164,627,333,29,ivory),rect(554,600,97,37,ivory)]
   add_name(0,x1,653,164,497);add_name(1,x2,630,554,651)
  else:
   ops.append(rect(95,y1,565,y2-y1,ivory))
   for j,x in enumerate([x1,x2]):
    cap=labels[j][1]*f
    add_name(j,x,(y1+y2+cap)/2,99 if j==0 else split,split if j==0 else 656)
 else:
  # Move the printed icon and the top of its slot together. Keep one icon per occurrence.
  ops += [rect(68,469,620,269,navy),rect(71,472,614,263,gold),rect(73,474,610,259,ivory)]
  indexes=[list(range(3)),list(range(3,len(labels)))]
  if n==7 and k!='l027':indexes=[list(range(4)),list(range(4,7))]
  for row,ids in enumerate(indexes):
   size=552/len(ids);y=480+row*129
   for col,i in enumerate(ids):
    x=378+(col-(len(ids)-1)/2)*size
    if labels[i][0]=='PAIR':
     ops.append(symbol(im,496,535,151,98,x-75,y-4))
     # The original brace and its two slots are copied, then the caption gets the same test.
     base=y+116
    else:
     w={5:96,6:82,7:74}[n]
     sx=centres[n][i]-w//2
     ops.append(symbol(im,sx,511,w,55,x-w/2,y))
     ops.append(symbol(im,sx,595,w,21,x-w/2,y+91))
     base=y+82
    if col:ops.append(label('+',x-size/2,y+63,19,copper))
    add_name(i,x,base,x-size/2+13,x+size/2-13)
  ops+=[rect(104,600,246,1,gold),rect(406,600,246,1,gold),label('+',378,611,20,copper)]
 assert [t[1] for t in tagged]==[z[0] for z in labels]
 for idx,t in enumerate(tagged):
  for v in tagged[:idx]:
   a,b,c,d=edges(t);e,g,u,j=edges(v)
   assert c+2<e or a-2>u or d+2<g or b-2>j
 return dict(op=ops,base=[r[1] for r in labels],target=[round(r[1]*f,3) for r in labels],ribbon=orig,lines=1 if len(tagged)==2 else 2,bounds=[201,740])

def glyph(ch):
 ctx.new_path();ctx.move_to(0,0);ctx.text_path(ch)
 path=''
 for typ,values in ctx.copy_path():
  path+='MLCZ'[int(typ)]+' '.join(str(round(n,2)).removesuffix('.0') for n in values)
 return [advance(ch),path]
def build():
 records={};alpha=set()
 for k in cards:
  im=trim(k)
  if k[0]=='w':assert word_gauge(im)[0]==metrics[k]['h']
  else:assert lot_gauge(im,k)==metrics[k]['labels']
  record={}
  for pct in [15,20]:
   variant=(word if k[0]=='w' else lot)(k,1+pct/100,im)
   record[pct]=variant
   for op in variant['op']:
    if op[0]=='t':alpha.update(op[1])
  records[k]=record
 (dest/'checks/plan.json').write_text(json.dumps(records,ensure_ascii=False,indent=1)+'\n')
 icons.save('checks/icons.png',optimize=True)
 print('Ready',len(records),'pairs',len(alpha),'glyphs')
 print('Smallest gap',min(z[20]['clear'] for k,z in records.items() if k[0]=='w'))
 return records,{ch:glyph(ch) for ch in sorted(alpha)}
