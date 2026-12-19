"""A second pass over the saved, tagged rasters. Pins the proof readers to the same input set."""
from edition import *
import re
def facts(z):
 old=z.get('three_facts',z.get('fixed'))
 if type(old)==dict:old=old['facts']
 return [f.get('wording',f.get('text')) for f in old[-3:]]
def text_match(k,z,old):
 card=v.wordcopy(k)
 ok(z['card']==card,k,'record')
 seq=[t for line in z['ability'] for t in line]
 reference_tiles=[t for line in old.get('tiles',old.get('records')) for t in line]
 if k=='w003':
  # MIGHTY's later column recovered one original pixel on the last 'your'.
  # The designated control for this one character is the actual retained study.
  import anchor
  pinned=[f for line in read(F/'mighty-parchment-01/first/checks.json')['tiles'] for f in line]
  ok(seq==pinned and len(pinned)==len(reference_tiles))
  ok([i for i,(a,b) in enumerate(zip(pinned,reference_tiles)) if a['mask']!=b['mask']]==[35])
  ok(pinned[35]['word']==reference_tiles[35]['word']=='your' and pinned[35]['original']==[666,749,719,771])
  ok(pinned[35]['mask']==anchor.collect()[1][34]['digest'])
  reference_tiles[35]=pinned[35]
 ok([(q['word'],q['mask'],q['scale']) for q in seq]==[(q['word'],q['mask'],q['scale']) for q in reference_tiles],k,'ability weights and casing')
 ok(' '.join(t['word'] for t in seq)=='ABILITY '+card['ABILITY_TEXT'])
 ok(all(t['scale']==1.2 for t in seq),k,'size')
 ok(card['TRIVIA_BULLETS']==v.selected[k]['facts']==facts(old) and len(facts(old))==3,k,'facts')
 fs=z['fields']
 ok(len({t['role'] for t in fs})==len(fs))
 for q in fs:
  x,y,r,b=q['src'];a,j,u,d=q['dst']
  ok((r-x,b-y)==(u-a,d-j),k,'learning size')
 for label in ['HEBREW','HEBREW_TRANSLIT','GREEK','GREEK_TRANSLIT']:
  ok(any(t['text']==card[label] for t in fs),k,label)
 for i,(label,side) in enumerate([('OT','left'),('NT','right')]):
  citation=card[label+'_VERSE_REF'];quote=card[label+'_VERSE_LINE']
  if k=='w003':
   ok(' '.join(t['text'] for t in fs if t['role'].startswith(label.lower()+'-') and 'heading' not in t['role'])==quote)
  elif k=='w008' and i==0:
   ok(' '.join(t['text'] for t in fs if t['group']==1)==quote)
   ok(all(not(t['src'][0]==416 and t['src'][1]==865) for t in fs))
  else:
   body=[t['text'] for t in fs if t['role'].startswith('v'+str(2*i+1)+'.') or t['role'].startswith('entire'+str(2*i+1))]
   ok(quote in body and citation in quote and (len(body)==1 or body[1]==citation),k,label,'verse')
  prefix=(side+'-refs') if k=='w003' else label
  reflines=[t['text'] for t in fs if t['role'].startswith(prefix) and t['role'][len(prefix):len(prefix)+1].isdigit()]
  norm=lambda s:' '.join(s.replace('•',' ').split())
  ok(norm(' '.join(reflines))==norm(label+' Refs: '+card[label+'_REFS']),k,label,'references',reflines)
 ok(not c.issues(z['checks']),k,'measures')
 return card
def record(args):
 d,k,idx=args
 for name,stamp in [('native','native'),('frame','frame'),('trim','image')]:
  p=d/name/(k+'.png');ok(sha(p)==idx[stamp],k,name,'file')
 nat,frame,tr=[rgb(d/n/(k+'.png')) for n in ['native','frame','trim']]
 ok(tr.size==(750,1050) and frame.size==(825,1125) and identical(c.cropprint(frame),tr))
 e=inventory[k]
 if k.endswith('000'):
  ok(sha(R/e['original_print'])==idx['frame'] and sha(R/e['source'])==idx['native'] and e['proof_sha256']==idx['image'])
  return dict(k=k,back=True)
 rec=d/'checks'/(k+'.json')
 z=read(rec);ok(sha(rec)==idx['ledger'] and z['id']==k and z['physical'] is None and z['approved'] is False)
 ok(nat.size==(1024,1536) and identical(c.print_fit(nat),frame))
 old=reference(k)
 ok(z['source']==old['source']==v.edition[k],k,'source pin')
 if k in L:
  n=z['source']['rules']['cards']
  ok(z['provisional'] and e['proof_sha256']==idx['image'] and z['joins']==n-1 and 5<=n<=7)
  ok(lot_batch.verify(k,20,'F',v.master(k),nat,tr,z['rewards'],z['diagram'],z['areas'])==z['minimum'])
  return dict(k=k,joins=n-1,slots=n,minimum=z['minimum'])
 card=text_match(k,z,old)
 if k in K:ok(idx['image']==e['proof_sha256'])
 else:
  issues0,proof=proof_air(k,z['geometry'],z['fields'])
  ok(not issues0 and json.loads(json.dumps(proof))==z['spacing'],k,'air')
 ok(idx['pixels']!=rows[k]['trim'])
 ob=v.data['entries'][k]['observation']
 ok(ob['pips']==15 and all(card[f]==a for f,a in ob['counts'].items()))
 im,ot=v.original(k)
 ok(identical(im.crop((0,0,1024,635)),nat.crop((0,0,1024,635))))
 ok(identical(ot.crop((0,0,750,431)),tr.crop((0,0,750,431))))
 # Independent print and native check of the three bullets and the actual text area.
 taps=sorted(b for b,p in c.components(nat,(84,1285,107,1440),120) if len(p)>30 and b[0]>=88 and b[2]<=104 and 6<=b[3]-b[1]<=14)
 ok(len(taps)==3,k,'fact markers')
 for a,b,zone in [(im,nat,(0,1242,1024,1429)),(ot,tr,(0,847,750,966)),(im,nat,(0,1458,1024,1536))]:
  ok(identical(a.crop(zone),b.crop(zone)),k,'learning originals')
 if k in ('w004','w008'):
  prior=rgb(H/'format-preview'/rows[k]['source']/(rows[k]['stem']+'.png'))
  ok(identical(prior.crop((0,940,750,1050)),tr.crop((0,940,750,1050))),k,'bottom rule')
 else:ok(identical(ot.crop((0,944,750,1050)),tr.crop((0,944,750,1050))),k,'lower text')
 for line in z['ability']:
  for q in line:
   ok(v.mask(tr.crop(v.trimbox(q['placed'])),119).histogram()[255]>4,k,'missing token')
 if k=='w003':
  audit=read(F/'mighty-parchment-01/first/checks.json')['audit']['play']
  ok(len(audit)==2*len(z['ability']) and all(y>=x for x,y in audit))
 refs=[len(card[q+'_REFS'].split(' • ')) for q in ('OT','NT')]
 return dict(k=k,facts=3,pips=15,fields=len(z['fields']),refs=refs,contacts=len(z['contacts']),
  lines=len(z['ability']),min_gap=min(z.get('geometry',z)['gaps']),checks=len(z['checks']),band=z.get('geometry',{}).get('fixed'))
def item(job):
 try:return record(job)
 except Exception as e:return dict(k=job[1],err=str(e)[:180],trace=traceback.format_exc()[-390:])
def inspect(d):
 idx=read(d/'index.json')
 with ProcessPoolExecutor(max_workers=4) as pool:result=list(pool.map(item,[(d,k,idx[k]) for k in W+L+['w000','l000']]))
 errors=[z for z in result if 'err' in z]
 print('errors',len(errors),[(z['k'],z['err']) for z in errors[:8]])
 if errors:print(errors[0]['trace']);raise ValueError('Audit failed')
 sums={key:sum(q.get(key,0) for q in result) for key in ['back','facts','slots','joins','pips','fields','checks','lines','contacts']}
 sums['refs']=[sum(q['refs'][i] for q in result[:90]) for i in (0,1)]
 ok([sums[j] for j in ['back','facts','slots','joins','pips']]==[2,270,170,140,1350])
 print(sums)
 write(D/'contents.json',dict(records=result,totals=sums,index=sha(d/'index.json'),physical=None))
if __name__=='__main__':inspect(D/sys.argv[1])
