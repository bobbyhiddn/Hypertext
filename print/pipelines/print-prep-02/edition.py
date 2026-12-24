"""Build one versioned private review set. No input writes and no external services."""
from clearance import *
from pilots import four
import lot_batch,shutil,subprocess,tempfile
R=Path('/home/cap/Code/Hypertext/.worktrees/christmas-2026')
def identical(a,b):
 return a.mode==b.mode=='RGB' and a.size==b.size and a.tobytes()==b.tobytes()
def pins():
 subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=P,check=True)
 subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=G,check=True)
 # Keep the independent inventory imports outside the older deck's module names.
 check="import preflight as q;import csv;assert list(csv.DictReader(open('source-check.csv')))==q.verify()"
 subprocess.run([sys.executable,'-B','-c',check],cwd=P,check=True)
 ok(set(inventory)==set(v.edition)==set(W+L+['w000','l000']))
 for k,e in v.edition.items():
  r=inventory[k]
  for key,b in [('source','source'),('print','original_print')]:
   ok(e[key]==r[b] and sha(R/r[b])==sha(v.R/e[key])==e[key+'_sha256']==r[key+'_sha256'],k,key)
  if k in W:
   f=(R/r['source']).parents[1]/'card.json'
   ok(sha(f)==e['recipe'],k,'recipe')
def sample(k,q):
 r=inventory[k];src=H/r['proof']
 out=rgb(q/(k+'-native.png'));tr=rgb(q/(k+'.png'))
 ok(sha(q/(k+'.png'))==sha(src)==r['proof_sha256'],k,'sample')
 if k=='w003':
  a=read(F/'mighty-study-01/v1/measurements.json');z=read(F/'mighty-parchment-01/first/checks.json')
  m=dict(card=v.wordcopy(k),ability=z['tiles'],checks=a['checks']+[s for s in z['checks'] if s['role'].startswith('play')],fields=a['fields'],contacts=z['contacts'],gaps=z['gaps'])
 else:m=read(q/(k+'.json'))
 m.update(id=k,gain=20,physical=None,approved=False,retained=sha(src),source=v.edition[k])
 return out,tr,m
def build(job):
 dest,k,q=job
 if k.endswith('000'):
  rec=inventory[k]
  original=R/rec['source'];page=R/rec['original_print'];front=H/rec['proof']
  ok(sha(front)==rec['proof_sha256'] and identical(rgb(page).crop((37,37,787,1087)),rgb(front)))
  for path,src in [('native',original),('frame',page),('trim',front)]:
   shutil.copyfile(src,dest/path/(k+'.png'))
  return dict(id=k,kind='back',label=rec['name'],image=sha(front),frame=sha(page),native=sha(original),pixels=c.pixels(rgb(front)))
 if k in K:out,tr,z=sample(k,q)
 elif k in W:
  out,tr,z=render(k)
  problems,z['spacing']=proof_air(k,z['geometry'],z['fields'])
  ok(not problems,k,problems)
  if k=='w008':z['excluded_repeat']={'word':'they','box':[416,865,473,897],'core':542,'authority':rows[k]['ledger']}
  z['approved']=False
 else:
  out,tr,z=lot_batch.build(k,20,'F')
  ok(json.loads(json.dumps(z))==reference(k),k,'Lot record')
  ok(c.pixels(out)==rows[k]['native'] and identical(tr,rgb(H/inventory[k]['proof'])),k)
  z.update(id=k,provisional=True)
 frame=c.print_fit(out)
 ok(frame.size==(825,1125) and out.size==(1024,1536) and tr.size==(750,1050))
 ok(identical(frame.crop((37,37,787,1087)),tr))
 ctl=Image.new('RGB',frame.size,frame.getpixel((0,0)))
 ctl.paste(out.resize((689,1034),Image.Resampling.LANCZOS),(68,45))
 ok(frame==ctl,k,'frame check')
 pins0={}
 for path,pic in [('native',out),('frame',frame),('trim',tr)]:
  file=dest/path/(k+'.png')
  if path=='trim' and inventory[k]['proof']:
   shutil.copyfile(H/inventory[k]['proof'],file)
  else:pic.save(file,compress_level=2,**({'dpi':(300,300)} if path!='native' else {}))
  ok(identical(rgb(file),pic),k,path)
  if path!='native':ok(all(abs(v-300)<0.02 for v in Image.open(file).info['dpi']),k,'resolution')
  pins0[path]=sha(file)
 if k in W:
  card=v.wordcopy(k);ok(card==z['card'],k,'content')
  ok(not c.issues(z['checks']) and z['gain']==20)
  ok(' '.join(t['word'] for line in z['ability'][1:] for t in line)==card['ABILITY_TEXT'])
  ok(all(t['scale']==1.2 for line in z['ability'] for t in line))
  ok(all(v.width(dict(b=r['src']))==v.width(dict(b=r['dst'])) and r['src'][3]-r['src'][1]==r['dst'][3]-r['dst'][1] for r in z['fields']))
  ok(c.pixels(tr)!=rows[k]['trim'],k,'superseded layout')
  original=v.master(k)
  ok(out.crop((0,0,1024,635))==original.crop((0,0,1024,635)),k,'art')
  ok(out.crop((0,1242,1024,1429))==original.crop((0,1242,1024,1429)),k,'facts')
  ok(out.crop((0,1458,1024,1536))==original.crop((0,1458,1024,1536)),k,'footer')
  if k not in ('w004','w008'):ok(out.crop((0,1429,1024,1458))==original.crop((0,1429,1024,1458)),k,'rail')
  else:
   t=F/rows[k]['source']/(rows[k]['stem']+'-native.png')
   ok(identical(out.crop((0,1429,1024,1458)),rgb(t).crop((0,1429,1024,1458))),k,'lower cap')
 file=dest/'checks'/(k+'.json');write(file,z)
 return dict(id=k,kind='Word' if k in W else 'Lot',label=inventory[k]['name'],image=pins0['trim'],frame=pins0['frame'],native=pins0['native'],pixels=c.pixels(tr),ledger=sha(file))
def one(job):
 try:return build(job)
 except Exception as e:return dict(id=job[1],problem=repr(e)[:270],trace=traceback.format_exc()[-650:])
def run(dest,keys):
 pins();dest.mkdir()
 for path in ['native','frame','trim','checks']:(dest/path).mkdir()
 with tempfile.TemporaryDirectory(dir=D) as tmp:
  q=Path(tmp);four(q)
  with ProcessPoolExecutor(max_workers=4) as pool:out=list(pool.map(one,[(dest,k,q) for k in keys]))
 bad=[z for z in out if 'problem' in z]
 print(len(keys)-len(bad),'checked, held',len(bad),bad[:2])
 if bad:write(dest/'held.json',bad);raise ValueError('Incomplete build')
 write(dest/'index.json',{e['id']:e for e in out})
 print('index',sha(dest/'index.json')[:16])
if __name__=='__main__':
 d=D/sys.argv[1];ok(d.parent==D and d.name.startswith(('run','test')))
 run(d,sys.argv[2:] or order()+K+L+['w000','l000'])
