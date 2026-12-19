from edges import measurements,ink_gap
"""Create independent study and Word proofs. All writes stay in the requested new folder."""
from render_parchment import *
import subprocess,os
D0=P/'restored-20261215'
R=Path('/home/cap/Code/Hypertext/.worktrees/christmas-2026')
deck={('w' if e['deck']=='cards'else'l')+'%03d'%e['id']:e for e in read(P/'christmas-2026/checks/deck.json')}
index=read(P/'print-prep-03/run01/index.json')
audit={r['k']:r for r in read(P/'print-prep-03/contents.json')['records']}
def write(p,z):p.write_text(json.dumps(z,ensure_ascii=False,sort_keys=True,indent=1)+'\n')
def same(a,b):return a.mode==b.mode=='RGB' and a.size==b.size and a.tobytes()==b.tobytes()
def checkpoints():
 assert len(deck)==122 and set(deck)==set(index)
 for k,item in deck.items():
  for role in ['print','source']:assert sha(R/item[role])==item[role+'_sha256'],(k,role)
  if k in keys:
   assert sha((R/item['source']).parents[1]/'card.json')==v.edition[k]['recipe']
   assert sha(P/f'print-prep-03/run01/checks/{k}.json')==index[k]['ledger']
  elif k.startswith('l'):
   original,=(D0/'Lots').rglob(Path(item['print']).name)
   assert original.read_bytes()==(R/item['print']).read_bytes()
def historical(d,k):
 r=d/'control'
 im=Image.open(r/(k+'.png')).convert('RGB')
 face=c.cropprint(c.print_fit(im))
 src=D0/'Word-references'/(refs[k]+'.png')
 assert same(face,Image.open(src))
 if k=='w003':
  base=read(P/'format-preview/mighty-parchment-01/first/checks.json')
  z=read(r/'mighty/measurements.json')
  z.update(gaps=base['gaps'],ability=base['tiles'],card=v.wordcopy(k))
  z['checks']+=[row for row in base['checks']if row['role'].startswith(('play','p'))]
 else:z=read(r/('others/'+k+'.json'))
 marks=[closed(t['placed']for t in ln)for ln in z['ability']]
 assert min(z['gaps'])>=4
 z.update(geometry=dict(axis=497,bar={'w003':927,'w004':935,'w015':954,'w065':930}[k],marks=marks,exact_control=sha(src)),gain=20)
 z['geometry']['close_pairs']=measurements(z,im,face)
 for tag,fn in [('native',list),('paper',c.trimbox)]:
  rr=[fn(t['dst'])for t in z['fields']]
  sep=min(v.gaps(a,b)for a,b in combinations(rr,2))
  precise=min([sep] if sep>=4 else [u[-1] for u in z['geometry']['close_pairs'] if u[0]==tag]+[6])
  if sep<(2 if tag=='paper'else 4):
   assert k=='w015' and tag=='native' and sep==3 and precise>=4
   z['geometry']['box_review']='SPEAK. John 8:38 and Acts 2:4 boxes have three blank native rows. Test the actual ink gap on both grids. Preserve the reference.'
  gap=min(fn(y)[1]-fn(x)[3]for x,y in pairwise(marks))
  assert sep>0 and gap>0,(k,tag,sep,gap)
  z['geometry'].setdefault('spacing',[]).extend([[tag,'control ink clearance',precise,2 if tag=='paper'else 4],[tag,'control ability lines',gap,2 if tag=='paper'else 4]])
 return im,face,z
def export(job):
 d,k=job
 try:
  src=v.master(k)
  assert same(src,Image.open(R/deck[k]['source']))
  out,tr,z=historical(d,k) if k in refs else draw(k)
  assert out.size==(1024,1536)and tr.size==(750,1050)
  card=z['card']; assert card==v.wordcopy(k) and card['WORD']==deck[k]['label']
  assert card==read(P/f'print-prep-03/run01/checks/{k}.json')['card']
  assert len(card['TRIVIA_BULLETS'])==audit[k]['facts']==3 and audit[k]['pips']==15
  assert [len(card[t+'_REFS'].split(' • '))for t in ['OT','NT']]==audit[k]['refs']
  assert ' '.join(a['word'] for ln in z['ability'][1:]for a in ln)==card['ABILITY_TEXT']
  assert all(a['scale']==1.2 for ln in z['ability']for a in ln)
  assert all(a[2]>=a[3]for a in z['geometry']['spacing']),z['geometry']['spacing']
  assert not c.issues(z['checks']) and z['gain']==20
  for row in z['fields']:
   x,y,r,t=row['src'];a,j,l,n=row['dst']
   assert (r-x,t-y)==(l-a,n-j)and min(a,r)>0
   assert a>z['geometry']['axis'] and l<=964
  for a in z['geometry']['marks']:assert 78<=a[0]<a[2]<z['geometry']['axis']-8
  orig=c.cropprint(c.print_fit(src))
  for b0 in [(0,0,1024,635),(0,1242,1024,1429),(0,1458,1024,1536)]:
   assert out.crop(b0)==src.crop(b0),b0
   l,t,r,b1=c.trimbox(b0);b2=l,t+3,r,b1-3
   assert orig.crop(b2)==tr.crop(b2)
  assert out.crop((0,635,52,1233))==src.crop((0,635,52,1233))
  assert out.crop((981,635,1024,1233))==src.crop((981,635,1024,1233))
  # Check the colour and texture directly on the lettered panel.
  zone=out.crop(h.zone);rgb=zone.convert('RGB')
  freq=rgb.getcolors(1000000);warm=sum(n for n,(r,g,b) in freq if r>=180 and r-b>35 and g-b>15)
  white=sum(n for n,pix in freq if min(pix)>246)
  total=zone.width*zone.height
  assert warm/total>.55 and white/total<.10 and len(freq)>1500,(k,warm/total,white/total)
  z['stock']=dict(warm=warm,white=white,total=total,colours=len(freq))
  frame=c.print_fit(out)
  test=Image.new('RGB',(825,1125),frame.getpixel((0,0)))
  test.paste(out.resize((689,1034),Image.Resampling.LANCZOS),(68,45))
  assert test==frame and frame.crop((37,37,787,1087))==tr
  for folder,img in [('native',out),('frame',frame)]:
   p=d/folder/(k+'.png')
   img.save(p,compress_level=3,**({'dpi':(300,300)} if folder=='frame'else {}))
   assert same(Image.open(p),img)
   z[folder+'_digest']=sha(p)
  z.update(id=k,paper=None,approved=False,master=deck[k]['source_sha256'],references=audit[k]['refs'])
  write(d/'checks'/(k+'.json'),z)
  return k,None
 except Exception:return k,traceback.format_exc()[-720:]
if __name__=='__main__':
 d=D/sys.argv[1]
 d.mkdir()
 checkpoints()
 for t in ('frame','checks','native'):(d/t).mkdir()
 with (d/'replay.log').open('w')as log:subprocess.run([sys.executable,'-B','references.py',str(d/'control')],stdout=log,check=True,cwd=D)
 with ProcessPoolExecutor(max_workers=5)as pool:r=dict(pool.map(export,[(d,k)for k in (sys.argv[2:]or keys)]))
 errors={k:t for k,t in r.items()if t};write(d/'exceptions.json',errors)
 print('of',len(r),'held',len(errors),list(errors));print(*list(errors.values())[:4],sep='\n')
 assert not errors
