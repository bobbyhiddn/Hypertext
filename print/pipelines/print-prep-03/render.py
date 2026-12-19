"""Offline contrast, lettering and print registration checks. No network calls."""
from place import *
from ink import plot
def layers(k,im,bg,layout,fields,meta):
 ink=Image.new('RGBA',im.size);guard=Image.new('L',im.size);parts=[]
 for a,r in fields:
  sx,sy,*_=r['src'];x,y,*_=r['dst'];u,b,p,q=c.translate(a['bb'],x-sx,y-sy)
  mask=a['raw'].getchannel('A')
  ok(not ImageChops.multiply(guard.crop((u,b,p,q)),mask).getbbox(),k,r['role'],'fringe')
  guard.paste(255,(u,b,p,q),mask);ink.paste(a['raw'],(u,b),mask)
 proof=bg.copy();c.draw(proof,layout,20)
 def patch(tag,box,layer):
  x,y,r,b=box;win=(x-9,y-9,r+9,b+9)
  m=layer.crop(win).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2.9))
  parts.append((tag,box,None,win,m))
 masks=ImageChops.difference(proof,bg).getchannel('R').point(lambda a:255 if a>35 else 0)
 for j,box in enumerate(meta['marks']):patch('p'+str(j),box,masks)
 for a,r in fields:patch(r['role'],r['dst'],guard)
 return ink,guard,parts
def spots(k,layout,out,tr):
 total=0;per=[]
 for row in layout:
  for a,x,y in row:
   u,b,rgba=plot(a,x,y,S);w,z=rgba.size
   core=ImageChops.multiply(rgba.getchannel('A').point(lambda c:255 if c==255 else 0),rgba.getchannel('R').point(lambda c:255 if c<=51 else 0))
   delta=ImageChops.difference(out.crop((u,b,u+w,b+z)),rgba.convert('RGB'))
   ok(Image.composite(delta,Image.new('RGB',(w,z)),core).getbbox() is None,k,'native core')
   l,t,r,d=c.trimbox((u,b,u+w,b+z))
   check=tr.crop((l-3,t-3,r+3,d+3)).getchannel('R').filter(ImageFilter.MinFilter(5))
   n=0
   for ix,val in enumerate(core.tobytes()):
    if not val:continue
    xx=31+int((u+ix%w+.5)*689/1024)-l+3;yy=8+int((b+ix//w+.5)*1034/1536)-t+3
    ok(check.getpixel((xx,yy))<142,k,'ability print',a.get('id'),xx,yy)
    n+=1
   ok(n>0,k,'empty ink');per.append(n);total+=n
 return total,per
def render(k):
 im,bg,layout,rec,fields,meta=position(k)
 old=c.cropprint(c.print_fit(im));ok(old==c.cropprint(rgb(v.R/v.edition[k]['print'])))
 ink,guard,parts=layers(k,im,bg,layout,fields,meta)
 levels={tag:0 for tag,*_ in parts}
 ok(len(levels)==len(parts),k,'duplicate label')
 shared=None
 for n in range(14):
  out=h.light(bg,parts,levels)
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
 card=v.wordcopy(k)
 ok(' '.join(t['word'] for q in rec[1:] for t in q)==card['ABILITY_TEXT'])
 ok(len(card['TRIVIA_BULLETS'])==3)
 ok(out.crop((0,0,1024,635))==im.crop((0,0,1024,635)) and out.crop((0,1242,1024,1429))==im.crop((0,1242,1024,1429)))
 ok(out.crop((0,1458,1024,1536))==im.crop((0,1458,1024,1536)) and tr.size==(750,1050))
 return out,tr,dict(id=k,source=v.edition[k],ability=rec,contacts=ability(k)[2],card=card,fields=[r for a,r in fields],checks=checks,
                    levels=levels,strokes=strokes,geometry=meta,gain=20,physical=None,approved=False)
def test(k):
 try:
  out,tr,z=render(k)
  return [k,True,len(z['checks']),min(z['geometry']['gaps']),z['geometry']['fixed']]
 except Exception as e:return [k,False,repr(e)[:290],traceback.format_exc().splitlines()[-5:-3]]
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4) as pool:b=list(pool.map(test,sys.argv[1:] or order()))
 write(D/'fit-check.json',b)
 print('Success',sum(q[1] for q in b),len(b))
 err=[(q[0],q[2]) for q in b if not q[1]];print(err[:12])
 if err:print(next(r[3] for r in b if not r[1]))
