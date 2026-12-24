from measure import *
from collections import Counter
from statistics import median
from math import ceil
from functools import lru_cache
import cairo
FONT='Noto Sans Condensed Medium'
ctx=cairo.Context(cairo.ImageSurface(cairo.FORMAT_A8,1,1))
opts=cairo.FontOptions()
opts.set_hint_style(cairo.HINT_STYLE_NONE)
opts.set_hint_metrics(cairo.HINT_METRICS_OFF)
ctx.set_font_options(opts)
ctx.select_font_face(FONT)
ctx.set_font_size(1000)
X=ctx.text_extents('x').height
CAP=ctx.text_extents('H').height
@lru_cache(None)
def advance(s):
 return round(ctx.text_extents(s).x_advance)
def word_gauge(im):
 letters,hist=analyse(im)
 peak=max(range(8,15),key=lambda n:hist[n])
 heights=[v-y for a,y,b,v,n in letters if abs(v-y-peak)<=1]
 assert len(heights)>=20
 return median(heights),len(heights)
# Each row to be reclaimed must be free of text. Preserve both edges of every panel.
def paper(im):
 mask=im.crop((80,0,677,1050)).convert('L')
 blank=[mask.crop((0,y,597,y+1)).getextrema()[0]>=130 for y in range(1050)]
 options=[]
 for a,b in [(558,615),(647,704),(735,783),(781,835),(968,990)]:
  for u,v in runs(blank[a:b]):
   lo=u+a; hi=v+a; count=hi-lo
   if count>=7:options.append([lo,hi,count-6])
 return options
lotlist=json.loads((series/'lots/manifest.json').read_text())['lots']
lots={f"l{r['id']:03}":r for r in lotlist}
centres={5:[156,264,379,494,602],6:[156,251,337,417,506,601],7:[150,225,300,375,450,525,601]}
def cap_measure(im,box,low=9):
 vals=[v-y for x,y,u,v,n in components(im,*box,112) if low<=v-y<=29 and 3<=u-x<=35 and n>9 and x>box[0] and u<box[2]]
 assert vals,box
 return median(vals),len(vals)
def lot_gauge(im,k):
 r=lots[k];n=r['cards'];recipe=r['recipe']
 # Fixed slots are the case-sensitive captions on the print. Wild groups use the exact brace captions.
 assert ref[k]['stats']==[r['chapter_value_points'],r['portion_visitor_letters'],r['portion_owner_letters']]
 assert r['name'].casefold()==ref[k]['title'].casefold()
 if recipe['kind']=='groups':
  z={'l001':[(108,699,508,739),(545,699,656,739)],'l015':[(103,697,450,733),(468,697,657,733)],'l016':[(100,652,367,694),(378,652,654,694)],'l026':[(100,627,512,655),(548,601,648,637)],'l030':[(97,612,396,652),(410,612,651,652)]}[k]
  return [[s['caption'],*cap_measure(im,b,13),s['count']] for s,b in zip(recipe['groups'],z,strict=True)]
 comp=recipe.get('composition',['NOUN','VERB','ADJECTIVE','NAME','TITLE'])
 ret=[]
 for i,t in enumerate(comp):
  x=centres[n][i];w=(47 if n==5 else 39 if n==6 else 33) if t=='ADJECTIVE' else (30 if t=='TITLE' else 32)
  h,num=cap_measure(im,(x-w,565,x+w,594))
  assert num>=2 and 10<=h<=20,(k,i,t,h,num)
  ret.append([t,h,num,1])
 if k=='l027':ret.append(['PAIR',*cap_measure(im,(512,633,633,659),13),2])
 assert sum(z[-1] for z in ret)==n
 return ret
def measure_all():
 m={}
 for k in cards:
  im=trim(k)
  if k[0]=='w':
   h,count=word_gauge(im)
   m[k]=dict(h=h,count=count,gaps=paper(im))
  else:
   m[k]=dict(labels=lot_gauge(im,k))
 (dest/'checks/measure.json').write_text(json.dumps(m,indent=1)+'\n')
 return m
def wrap_simple(s,h,mw=606):
 lines=['']; scale=h/X
 for w in s.split():
  new=(lines[-1]+' '+w).strip()
  if advance(new)*scale+(84 if len(lines)==1 else 0)<=mw:lines[-1]=new
  else:lines.append(w)
 return lines
if __name__=='__main__':
 m=measure_all()
 print('Median lowercase heights',Counter(z['h'] for k,z in m.items() if k[0]=='w'))
 for k,z in m.items():
  if k[0]=='l':print(k,' '.join(f'{t} {h:g}' for t,h,_,_ in z['labels']))
 for f in [1.15,1.2]:
  counts=Counter(); fail=[]
  for k,v in m.items():
   if k[0]!='w':continue
   h=v['h']*f
   lines=wrap_simple(ref[k]['body'],h)
   ht=ceil(h*((len(lines)-1)*2.14+1.86)+18)
   a=sum(x[2] for x in v['gaps'])
   counts[len(lines)]+=1
   if ht>102+a:fail.append((k,ht,102+a,ht-102-a))
   if k in ('w003','w004','w065','w019'):print(k,ht,102+a,lines)
  print(f,counts,'over',len(fail),fail)
