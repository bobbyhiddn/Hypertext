"""Print proof 03. Shared gilded frame made from the MIGHTY stock."""
from paired03 import *
from register03 import fixed,shade,rail_id
from word import bottom_clearance
from integrity import contrast
from render import layers,spots
from clearance import proof_air
@cache
def plate():
 s=h.framed();p=s.copy();p.paste(h.stock(),h.zone)
 # Retain the four corners and top. Use an unornamented portion of the shaft.
 for box in [(52,635,981,647),(52,647,79,1233),(960,647,981,1233)]:
  p.paste(s.crop(box),box)
 seg=s.crop((482,682,513,871))
 for (x,y),(r,b) in pairwise(CONTOUR):
  if x==r:
   p.paste(seg.resize((13,b-y),Image.Resampling.LANCZOS),(x-6,y))
  else:
   a,z=sorted((x,r))
   p.paste(seg.transpose(Image.Transpose.ROTATE_90).resize((z-a+1,11),Image.Resampling.LANCZOS),(a,y-5))
 bar=s.crop((535,912,944,942)).resize((973-TAB,11),Image.Resampling.LANCZOS)
 p.paste(bar,(TAB,CROSS-5))
 d=ImageDraw.Draw(p)
 for x,y in [*CONTOUR[1:-1],(TAB,CROSS),(AXIS,645)]:
  d.polygon([(x-6,y),(x,y-6),(x+6,y),(x,y+6)],fill='#ac7534',outline='#754623')
  d.polygon([(x-4,y),(x,y-4),(x+4,y),(x,y+4)],fill='#f3d28b',outline='#ffd889')
  d.line((x-2,y,x+2,y),fill='#ad7130')
 # One tiny separator at the heading gap. No interrupted or floating dividers.
 d.line((845,NOTES+2,845,NOTES+25),'#935926')
 d.line((846,NOTES+2,846,NOTES+25),'#f4d699')
 return p.crop(h.zone)
def ground(k,im,meta):
 out=im.copy();out.paste(plate(),h.zone)
 for i in (0,1):
  for z in bands(k,im,i)[0]:
   l,t,r,b=z['bb']
   if b>1233:
    out.paste(h.stock().crop((l-52,345,r-52,345+b-1233)),(l,1233,r,b))
 # Extend the same foot through the resampling kernel. Retain the fact area.
 foot=(AXIS-11,1233,AXIS+11,1239)
 out.paste(h.framed().crop(foot),foot)
 if k in ('w004','w008'):
  bottom_clearance(k,im,out,0)
  for a,b in [(43,86),(953,993)]:out.paste(im.crop((a,1391,b,1429)),(a,1391))
 box=meta['marks'][0]
 c.wing(ImageDraw.Draw(out),(LEFT+LEFT_EDGE)//2,(box[1]+box[3])//2,LEFT+2,LEFT_EDGE-2,102)
 return out
def position(k):
 layout,rec,fields,meta=grid(k)
 im=v.master(k);out=ground(k,im,meta)
 return im,out,layout,rec,fields,meta
def render(k):
 im,bg,layout,rec,fields,meta=position(k)
 old=c.cropprint(c.print_fit(im));ok(old==c.cropprint(rgb(v.R/v.edition[k]['print'])))
 ink,guard,parts=layers(k,im,bg,layout,fields,meta)
 levels={tag:0 for tag,*_ in parts}
 ok(len(levels)==len(parts),k,'duplicate label')
 shared=None
 for n in range(14):
  out=shade(bg,parts,levels)
  c.draw(out,layout,20);out.paste(ink,(0,0),guard)
  tr=c.cropprint(c.print_fit(out))
  checks=[c.measure(im,old,out,tr,r) for a,r in fields]
  if any(t['missed'] for t in checks):
   checks=contrast(k,im,old,out,tr,fields)
  for j,b in enumerate(meta['marks']):
   src=rec[0][0]['original'] if j==0 else v.data['entries'][k]['observation']['body']['box']
   checks.append(dict(role='p'+str(j),native=[c.strength(z.crop(q)) for z,q in [(im,src),(out,b)]],
    print=[c.strength(z.crop(c.trimbox(q))) for z,q in [(old,src),(tr,b)]],missed=0))
  errs=c.issues(checks)
  if not errs:break
  if all(levels[tag]>=100 for tag,*_ in errs):break
  for tag,(x,y),(u,t),loss in errs:levels[tag]=min(100,levels[tag]+max(6,round(2.8*max(x-y,u-t))))
 ok(not errs,k,'contrast',errs[:4])
 for a,r in fields:ok(v.spot(im,out,a,r['dst']),k,'core moved',r['role'])
 strokes=spots(k,layout,out,tr)
 before=rail_id(bg,c.cropprint(c.print_fit(bg)))
 after=rail_id(out,tr)
 ok(before==after,k,'divider drift',[(i,a==b)for i,(a,b)in enumerate(zip(before,after))])
 meta['rail_id']=after
 card=v.wordcopy(k)
 ok(' '.join(t['word'] for q in rec[1:] for t in q)==card['ABILITY_TEXT'])
 ok(len(card['TRIVIA_BULLETS'])==3)
 ok(out.crop((0,0,1024,635))==im.crop((0,0,1024,635)) and out.crop((0,1242,1024,1429))==im.crop((0,1242,1024,1429)))
 ok(out.crop((0,1458,1024,1536))==im.crop((0,1458,1024,1536)) and tr.size==(750,1050))
 return out,tr,dict(id=k,source=v.edition[k],ability=rec,contacts=atoms(k)[2],card=card,fields=[r for a,r in fields],checks=checks,
                    levels=levels,strokes=strokes,geometry=meta,gain=20,physical=None,approved=False)
def test(k):
 try:
  out,tr,z=render(k)
  problems,air=proof_air(k,z['geometry'],z['fields'])
  ok(not problems,k,problems)
  if k in K+['w020','w023','w057','w014','w090','w036','w070']:
   folder=D/'working03';folder.mkdir(exist_ok=True)
   tr.save(folder/(k+'.png'));write(folder/(k+'.json'),z)
  return [k,True,len(z['checks']),min(z['geometry']['gaps']),z['geometry']['fixed']]
 except Exception as e:return [k,False,repr(e)[:290],traceback.format_exc().splitlines()[-5:-3]]
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4) as pool:b=list(pool.map(test,sys.argv[1:] or order()))
 write(D/'render03.json',b)
 print('Success',sum(q[1] for q in b),len(b))
 err=[(q[0],q[2]) for q in b if not q[1]];print(err[:12])
 if err:print(next(r[3] for r in b if not r[1]))
