from edges import isolated
from surface import *
from PIL import ImageOps
def digest(x):return hashlib.sha256(x).hexdigest()
def sha(p):return digest(p.read_bytes())
def tiles(k,z,T,m):
 table=[q for l in z['ability'] for q in l]
 # Recover the exact 120% anti-aliased tiles, once, directly from original lettering.
 items=[]; rec=[]
 for orig,u,(x,y),box in zip(table,T,m['positions'],m['boxes'],strict=True):
  assert orig['scale']==1.2 and orig['word']==u.get('token','ABILITY')
  l,t,a=reg.plot(u,*orig['xy'],1.2);x0,y0,x1,y1=orig['placed']
  assert a.getchannel('A').point(lambda p:255 if p>=95 else 0).getbbox()==(x0-l,y0-t,x1-l,y1-t)
  items.append((a,l-x0,t-y0))
  rec.append(dict(orig,placed=box,xy=[orig['xy'][0]+x-x0,orig['xy'][1]+y-y0],ink=digest(a.tobytes())))
 lines=[[rec[n]for n in row]for row in m['ability']]
 assert ' '.join(a['word'] for line in lines[1:]for a in line)==z['card']['ABILITY_TEXT']
 return items,lines
def layers(im,m,items,roles):
 ink=Image.new('RGB',im.size);guard=Image.new('L',im.size)
 def put(tile,x,y):
  mask=tile.getchannel('A')
  box=x,y,x+tile.width,y+tile.height
  assert not ImageChops.multiply(guard.crop(box),mask).getbbox(),('overlap',box)
  guard.paste(mask,box,mask.point(lambda t:255 if t else 0));ink.paste(tile.convert('RGB'),(x,y))
 for (tile,dx,dy),(x,y)in zip(items,m['positions'],strict=True):put(tile,x+dx,y+dy)
 for a,r in roles:
  x,y=r['dst'][:2]
  put(a['raw'],x+a['bb'][0]-a['b'][0],y+a['bb'][1]-a['b'][1])
 # Soft, ink-shaped highlights from the original December 13 recipe.
 assert guard.getbbox()[0]>=78 and guard.getbbox()[2]<=964
 parts=[]
 for tag,(x,y,r,t)in [(f'p{n}',box)for n,box in enumerate(m['marks'])]+[(r['role'],r['dst'])for a,r in roles]:
  win=x-9,y-9,r+9,t+9
  mask=guard.crop(win).point(lambda v:255 if v>=45 else 0).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2.9))
  parts.append((tag,(x,y,r,t),None,win,mask))
 assert len(set(t[0] for t in parts))==len(parts)
 return ink,guard,parts
def inspect(k,im,old,out,tr,roles,m,rec):
 checks=[c.measure(im,old,out,tr,r)for a,r in roles]
 if any(row['missed']for row in checks):checks=isolated(k,im,old,out,tr,roles)
 for i,box in enumerate(m['marks']):
  src=rec[0][0]['original'] if not i else v.data['entries'][k]['observation']['body']['box']
  checks.append(dict(role='p'+str(i),missed=0,native=[c.strength(im.crop(src)),c.strength(out.crop(box))],print=[c.strength(old.crop(c.trimbox(src))),c.strength(tr.crop(c.trimbox(box)))]))
 return checks
def draw(k):
 im,z,T,roles,m=placement(k)
 old=c.cropprint(c.print_fit(im))
 assert old==c.cropprint(Image.open(v.R/v.edition[k]['print']).convert('RGB'))
 items,rec=tiles(k,z,T,m)
 bg=plate(k,im,m)
 ink,guard,parts=layers(im,m,items,roles)
 levels={p[0]:0 for p in parts}
 axis=m['axis']
 for i in range(16):
  out=h.light(bg,parts,levels)
  out.paste(ink,(0,0),guard)
  tr=c.cropprint(c.print_fit(out))
  checks=inspect(k,im,old,out,tr,roles,m,rec)
  errs=c.issues(checks)
  if not errs:break
  if all(levels[r]>=100 for r,*_ in errs):break
  for tag,(x,y),(u,t),loss in errs:levels[tag]=min(100,levels[tag]+max(7,round(2.8*max(x-y,u-t))))
 assert not errs,(k,errs[:5])
 for a,r in roles:assert v.spot(im,out,a,r['dst']),(k,r['role'])
 ink_count=checkplay(items,m['positions'],out,tr)
 railbox=(axis-4,651,axis+4,1227)
 assert bg.crop(railbox)==out.crop(railbox)
 assert c.cropprint(c.print_fit(bg)).crop(c.trimbox(railbox))==tr.crop(c.trimbox(railbox))
 assert m['bar']-m['mid']>=36 and tr.size==(750,1050)
 return out,tr,dict(id=k,geometry=m,strokes=ink_count,fields=[r for a,r in roles],card=z['card'],ability=rec,checks=checks,levels=levels,gain=20)
def trial(k):
 try:
  out,tr,z=draw(k)
  folder=D/sys.argv[1];folder.mkdir(exist_ok=True)
  tr.save(folder/(k+'.png'))
  (folder/(k+'.json')).write_text(json.dumps(z,sort_keys=True))
  return k,None
 except Exception:return k,traceback.format_exc().splitlines()[-5:]
if __name__=='__main__':
 ks=sys.argv[2:] or [k for k in keys if k not in refs]
 with ProcessPoolExecutor(max_workers=5)as pool:r=dict(pool.map(trial,ks))
 fails={k:v for k,v in r.items()if v}
 print('total',len(ks),'failed',len(fails));print(*[(k,t[-1][:220]) for k,t in fails.items()][:18],sep='\n')
 if fails:print(next(iter(fails.values())))
