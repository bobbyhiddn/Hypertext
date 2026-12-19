"""Rebuild two isolated sets from registered sources. No cache of rendered cards."""
from band5 import *
from contacts4 import plain5
from concurrent.futures import ProcessPoolExecutor
from traceback import format_exc
from collections import Counter
cohort5=sorted(joins+['w057'])
def plan5(k,g,v):
 if k=='w057' and v=='D':
  yield [0,[8,19,27],[],'title',0,*([9.5,0,0] if g==15 else [7.75,10,-3])]
  return
 seq=[q['token'] for q in compose(k)[1]]
 def rank(opt):
  cost,a,b,style,_,_=opt
  if style=='lead' and a[0]==1:cost+=1200
  if v=='F' and b and seq[a[-1]] in ('If','Then','then'):cost-=180
  for n in (a+b)[:-1]:
   x,y=seq[n-1:n+1]
   if (x,y) in [('card','type'),('named','type'),('your','hand.'),('that','chosen'),('of','those'),
      ('those','cards'),('revealed','card'),('each','other'),('that','revealed'),('Chapter','Lot')]:cost+=700
   if x in ('a','If','each','the','other','of','your','in','that','those','from','to','any'):cost+=290
  return cost,opt
 yield from sorted(search(k,g,v),key=rank)
def choose5(k,g,v,opt):
 return band5(g,opt) if k=='w057' and v=='D' else blocks(k,g,v,opt)
def spot5(k,o,t,z):
 h,tiles,proof,logs=compose(k)
 results=[];byid={p['index']:p for row in z['records'] for p in row}
 # The public ledger rounds anchors to four decimals. Recover the actual
 # floating point origin from the deterministic layout plus integral baseline.
 rows5a=choose5(k,z['gain'],z['layout'],z['layout_spec'])
 pos={a.get('id'):(u,v) for b0 in rows5a for row in b0['lines'] for a,u,v in row}
 require(len(pos)==len(byid)==len(tiles)+1)
 for n,r in byid.items():
  a=h if n is None else tiles[n]
  x,dy=pos[n];y=dy+round(r['xy'][1]-dy);s=r['scale']
  require([round(x,4),round(y,4)]==r['xy'])
  u,v,rgba=plot(a,x,y,s)
  m=rgba.getchannel('A')
  # Strong strokes must remain dark in the native master and near their print centres.
  core=ImageChops.multiply(m.point(lambda c:255 if c==255 else 0),
      rgba.getchannel('R').point(lambda c:255 if c<=51 else 0))
  region=(u,v,u+rgba.width,v+rgba.height)
  outside=ImageChops.difference(o.crop(region),rgba.convert('RGB'))
  require(Image.composite(outside,Image.new('RGB',rgba.size),core).getbbox() is None,k,n,'native stroke')
  l,b,d,e=trimbox(r['placed'])
  printmask=t.crop((l-2,b-2,d+2,e+2)).getchannel('R').filter(ImageFilter.MinFilter(5))
  opaque=0
  for ix,val in enumerate(core.tobytes()):
   if not val:continue
   xx=31+int((u+ix%core.width+.5)*689/1024)-l+2
   yy=8+int((v+ix//core.width+.5)*1034/1536)-b+2
   require(printmask.getpixel((xx,yy))<142,k,n,'print loss',xx,yy)
   opaque+=1
  require(opaque>0,(k,n,'no opaque black'))
  results.append([n,opaque,x,y])
 report={'opaque':results}
 if k=='w052':
  require(tiles[19]['token']=='in' and tiles[3]['token']=='top')
  report['dot']=[]
  for pic,fn in [(o,list),(t,trimbox)]:
   x,y,r,b=fn(byid[19]['placed'])
   a=pic.crop((x,y,x+round((r-x)*.33),y+round((b-y)*.5))).getchannel('R')
   rows5=[a.crop((0,i,a.width,i+1)).getextrema()[0] for i in range(a.height)]
   require(any(p>200 and min(rows5[:i])<50 and min(rows5[i+1:])<50 for i,p in enumerate(rows5) if 0<i<len(rows5)-1),k,'dot',rows5)
   report['dot'].append(rows5)
 return report
def render5(k,g,v):
 im,pr=original(k);lim=panel_limit(k);z=None
 for i,opt in enumerate(plan5(k,g,v)):
  if i>=100:break
  bb=choose5(k,g,v,opt)
  if minimum(k,g,v,bb)>lim:continue
  out=im.copy();area=[53,635,981,1033]
  out.paste('#FFF6E0',tuple(area))
  z=ability(out,k,g,v,lim,opt,bb);break
 require(z is not None,k,g,v,'no fit',lim)
 top=z['end']+space(k)+2
 art,lines,edges=layers(out,k,v,top)
 ensure_area(im,out,[area])
 trim=cropprint(print_fit(out));ensure_trim(pr,trim,[area])
 fixed=draw_fixed(k,im,pr,out,trim)
 check_ink4(k,g,z,trim)
 audit=contrast(k,im,pr,out,trim,art)
 z['spacing']=check_geometry(k,z,lines,art)
 z.update(card=k,gain=g,layout=v,version='deck-05',approved=False,physical=None,source=edition[k],
   fixed=fixed,fields=[r for f,r in art],lines=lines,edges=edges,areas=[area],audit=audit,
   native=pixels(out),trim=pixels(trim),held=issues(audit),breaks=compose(k)[3])
 z['registration']=spot5(k,out,trim,z)
 require(not z['held'],k,z['held'][:2])
 return out,trim,plain5(z)
def build5(job):
 d,k=job;good=[];bad=[]
 for g in [15,20]:
  for v in 'DEF':
   tag=f'{k}-{g}{v}'
   try:
    im,tr,rec=render5(k,g,v)
    if d:
     im.save(d/(tag+'-native.png'),compress_level=2)
     tr.save(d/(tag+'.png'),compress_level=3,dpi=(300,300))
     write(d/(tag+'.json'),rec)
    good.append([tag,min(rec['gaps']),rec['reading']])
   except Exception as e:bad.append([tag,str(e)[:150],format_exc().splitlines()[-6:-3]])
 if d and not bad:original(k)[1].save(d/(k+'-original.png'),compress_level=3,dpi=(300,300))
 return good,bad
def run5(name):
 d=None
 if name!='test':
  require(name.startswith('cards') and name[5:].isdigit())
  d=BASE5/name;d.mkdir()
 require(plain5(pins5())==read(BASE5/'in-card.json'))
 with ProcessPoolExecutor(max_workers=4) as pool:
  results=list(pool.map(build5,[(d,k) for k in cohort5]))
 good=[z for a,b in results for z in a];bad=[z for a,b in results for z in b]
 print('rendered',len(good),'held',len(bad),'reasons',Counter(z[1][:55] for z in bad).most_common(6))
 if bad:print(bad[:3])
 if d:write(d/'results.json',dict(good=good,bad=bad))
 require(not bad and len(good)==84)
 print('minimum gap',min(t[1] for t in good))
if __name__=='__main__':run5(sys.argv[1])
