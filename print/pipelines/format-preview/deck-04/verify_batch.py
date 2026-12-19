"""Open every saved file independently. Compare the contract with the printed output."""
from word4 import *
from copy import deepcopy
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
def checkfiles():
 for group in ['cards01','cards02']:
  d=root/group
  expected=read(root/'cards.json')
  require({f.name:digest(f) for f in d.iterdir()}==expected)
  log=read(d/'results.json')
  require(not log['bad'] and len(log['good'])==432)
  require(set(a[0] for a in log['good'])=={k+'-'+str(g)+v for k in simple+more for g in [15,20] for v in 'DEF'})
def receive():
 rc=read(root/'receipt.json');paper=read(root/'verification.json')
 require(rc['delivered'] and rc['persisted'] and rc['status']=='ok' and len(rc['attachments'])==2)
 for g,a in zip([15,20],rc['attachments']):
  path=root/'pages01'/f'Hypertext-Flow-{g}.pdf'
  require(a['persisted'] and a['state']=='delivered' and Path(a['original_path'])==path)
  require(digest(path)==a['sha256']==paper['pdf'][path.name]['sha256']==digest(Path(a['content_ref'])))
  require(a['size_bytes']==path.stat().st_size and a['artifact_id']=='sha256:'+a['sha256'])
def check(k,g,v,im,pr,out,tr,z):
 require(z['card']==k and z['layout']==v and z['gain']==g,'wrong design')
 require(z['source']==edition[k] and z['approved'] is False and z['physical'] is None)
 require(not z['held'] and not issues(z['audit']),'contrast')
 require(z['areas']==[[53,635,981,1033]])
 ensure_area(im,out,z['areas']);ensure_trim(pr,tr,z['areas'])
 require(z['fixed']==json.loads(json.dumps(draw_fixed(k,im,pr,out,tr))),'script or facts')
 check_ink4(k,g,z,tr)
 require(z['breaks']==json.loads(json.dumps(compose(k)[3])))
 require(z['native']==pixels(out) and z['trim']==pixels(tr)==pixels(cropprint(print_fit(out))),'print')
 # Regenerate placements on a fresh blank field and demand byte equality.
 top=z['end']+space(k)+2
 fresh=im.copy();fresh.paste('#FFF6E0',tuple(z['areas'][0]))
 layout=z['layout_spec'];bb=blocks(k,g,v,layout)
 rebuilt=ability(fresh,k,g,v,panel_limit(k),layout,bb)
 for name in ('records','marks','gaps','end','reading','contacts'):
  require(json.loads(json.dumps(rebuilt[name]))==z[name],name)
 art,lines,edges=layers(fresh,k,v,top)
 require(pixels(fresh)==pixels(out),'strokes')
 require(json.loads(json.dumps([r for f,r in art]))==z['fields'] and lines==z['lines'] and edges==z['edges'],'fields')
 require(check_geometry(k,z,lines,art)==z['spacing'],'spacing')
 require(contrast(k,im,pr,out,tr,art)==z['audit'],'contrast measurement')
 return [min(z['gaps']),len(art),sum(len(u.get('shared',[])) for u in z['audit'])]
def fetch(k,g,v):
 d=root/'cards01';p=k+'-'+str(g)+v
 out,tr=[Image.open(d/(p+suffix)).convert('RGB') for suffix in ['-native.png','.png']]
 return [*original(k),out,tr,read(d/(p+'.json'))]
def percard(k):
 require(pixels(Image.open(root/'cards01'/(k+'-original.png')))==pixels(original(k)[1]))
 return {f'{k}-{g}{v}':check(k,g,v,*fetch(k,g,v)) for g in [15,20] for v in 'DEF'}
def negative():
 held=[]
 def test(k,tag,edit):
  im,pr,out,tr,z=fetch(k,20,'F')
  edit(out,tr,z)
  try:check(k,20,'F',im,pr,out,tr,z)
  except (ValueError,AssertionError):held.append(tag)
  else:raise ValueError('negative passed',tag)
 for k in ['w001','w014','w057','w090']:
  test(k,'lost fact',lambda o,t,z:z['fixed']['facts'].pop())
  test(k,'wrong reference',lambda o,t,z:z['fields'][1].update(text='wrong'))
  test(k,'wrong gap',lambda o,t,z:z['spacing'][0]['placed'].pop())
  test(k,'missing script',lambda o,t,z:o.paste('white',(150,1090,420,1180)))
  test(k,'changed rule',lambda o,t,z:z['records'][-1][-1].update(word=''))
  test(k,'changed trim',lambda o,t,z:t.paste('white',(90,540,610,683)))
  test(k,'changed scale',lambda o,t,z:z['records'][0][0].update(scale=1.01))
 return held
if __name__=='__main__':
 receive();checkfiles()
 with ProcessPoolExecutor(max_workers=4) as pool:
  scores={p:r for res in pool.map(percard,sorted(simple+more)) for p,r in res.items()}
 bad=negative();require(len(scores)==432 and len(bad)==28)
 write(root/'checks'/'regression.json',dict(checked=scores,blocked=bad))
 print('saved',len(scores),'min gap',min(t[0] for t in scores.values()),'zones',sum(t[1] for t in scores.values()),'shared print pixels',sum(t[2] for t in scores.values()),'negatives',len(bad))
