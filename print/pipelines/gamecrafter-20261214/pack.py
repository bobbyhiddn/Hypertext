"""Build the private layout 01 review kit. Immutable inputs, one set per game."""
from pathlib import Path
import hashlib,sys,json,re,csv,shutil,collections
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
D=Path(__file__).resolve().parent
P=D.parent/'print-prep-03'
SRC=P/'run01'
GUIDE=D.parent/'illustrated'/'fold-03'/'first'/'Hypertext-Folding-Guide-03.pdf'
KIT=D/'Parallel-01'
UP=KIT/'Upload'
HOME=D/'Paper'
A=D/'margin02'
B=D/'margin03'
def read(p):return json.loads(p.read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def file_sha(p):return sha(p.read_bytes())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=1,ensure_ascii=False)+'\n')
def rgb(p):
 with Image.open(p) as im:
  assert im.mode=='RGB'
  return im.copy()
src=read(SRC/'index.json')
moves=read(A/'position.json')
W=['w%03d'%i for i in range(1,91)]
L=['l%03d'%i for i in range(1,31)]
keys=W+L+['w000','l000']
assert sorted(moves)==sorted(src)==sorted(keys)
proofrows={row['k']:row for row in read(P/'contents.json')['records']}
def path(k):
 n=int(k[1:]); kind='Words' if k[0]=='w' else 'Lots'
 short=kind[:-1];label=src[k]['label']
 parent=Path('Upload')/kind
 if not n:return parent/f'HX01-{short}-Back.png'
 stop=90 if kind=='Words' else 30
 start=(n-1)//25*25+1
 assert re.fullmatch(r'[A-Z0-9 -]+',label),label
 return parent/('%03d-%03d'%(start,min(start+24,stop)))/('HX01-%s-%03d-%s.png'%(short,n,label.title().replace(' ','-')))
def check_source(k):
 # Verify both clean masters, the common frame, every reading register and every old/new role.
 obj=src[k]
 assert obj['id']==k and file_sha(SRC/'frame'/f'{k}.png')==obj['frame']
 assert file_sha(SRC/'native'/f'{k}.png')==obj['native']
 z={}
 if not k.endswith('000'):
  z=read(SRC/'checks'/f'{k}.json')
  assert file_sha(SRC/'checks'/f'{k}.json')==obj['ledger']
  assert not z['approved'] and z['physical'] is None and z['gain']==20
 if k in W:
  u=read(D/'build01'/f'{k}.json')
  assert u==read(D/'build02'/f'{k}.json')
  assert u['paper_test'] is None and not u['approved']
  assert min(x[2]-x[3] for x in u['clearance'])>=0
  assert u['layout']['word']==k and u['layout']['tab']==1
  assert u['layout']['rules']==read(D/'build01/w003.json')['layout']['rules']
  assert u['layout']['regions']==read(D/'build01/w003.json')['layout']['regions']
  assert u['native']==sha(rgb(D/'build01/native'/f'{k}.png').tobytes())
  assert sum(u['strokes'][1])==u['strokes'][0] and min(u['strokes'][1])>0
  c=z['card'];pr=proofrows[k]
  assert len(c['TRIVIA_BULLETS'])==pr['facts']==3 and pr['pips']==15
  assert c['WORD']==obj['label']
  words=[item for line in z['ability']for item in line]
  assert all(q['scale']==1.2 for q in words) and all(t['scale']==1 for t in z['fields'])
  assert ' '.join(words[i]['word'] for line in u['layout']['lines'][0]for i in line if i)==c['ABILITY_TEXT']
  assert [i for group in u['layout']['lines'] for line in group for i in line]==list(range(len(words)+len(z['fields'])))
  assert [len(c[ref+'_REFS'].split(' • '))for ref in ['OT','NT']]==pr['refs']
  assert all(row['missed']==0 for row in u['contrast'])
  return dict(ability=c['ABILITY_TEXT'],checks=len(u['clearance']),refs=pr['refs'],contrast=len(u['contrast']),facts=3,pips=15)
 if k in L:
  assert z['layout']=='F' and z['joins']+1==z['source']['rules']['cards']
  for row in z['diagram']:
   assert len(row['dst'])==4
  return dict(slots=z['joins']+1,joins=z['joins'])
 return dict(back=True)
def extract(k):
 metrics=check_source(k)
 name=f'{k}.png';infile=A/name; upload=KIT/path(k)
 assert infile.read_bytes()==(B/name).read_bytes()
 with Image.open(infile) as im:
  assert im.format=='PNG' and im.mode=='RGB' and im.size==(825,1125) and all(abs(t-300)<.02 for t in im.info['dpi'])
  assert sha(im.tobytes())==moves[k]['pixels']
  tr=im.crop((37,37,787,1087))
  if k.endswith('000'):assert tr.tobytes()==rgb(SRC/'trim'/name).tobytes()
  assert all(im.crop(box).getbbox() for box in [(0,0,825,37),(0,1087,825,1125),(0,0,37,1125),(787,0,825,1125)])
 upload.parent.mkdir(parents=True,exist_ok=True)
 if upload.exists():assert upload.read_bytes()==infile.read_bytes()
 else:shutil.copyfile(infile,upload)
 tile=HOME/'trim'/name
 tr.save(tile,dpi=(300,300),compress_level=3)
 assert rgb(tile).tobytes()==tr.tobytes()
 return dict(id=k,kind=src[k]['kind'],label=src[k]['label'],file=path(k).as_posix(),upload=file_sha(upload),image=file_sha(tile),pixels=sha(tr.tobytes()),**metrics)
def total(z):
 assert set(z)==set(keys) and len({r['upload']for r in z.values()})==len(keys)==len({r['pixels']for r in z.values()})
 assert len({Path(r['file']).name.lower() for r in z.values()})==len(keys)
 assert set(p.relative_to(KIT).as_posix()for p in UP.rglob('*')if p.is_file())==set(r['file']for r in z.values())
 cnt=collections.Counter(str(path(k).parent) for k in W+L)
 assert [cnt[p]for p in sorted(cnt)]==[25,5,25,25,25,15]
 nums={field:sum(r.get(field,0)for r in z.values())for field in ['slots','joins','pips','facts','checks','contrast']}
 nums['refs']=[sum(z[k]['refs'][i]for k in W)for i in range(2)]
 assert {n:nums[n]for n in ['slots','joins','pips','facts','refs']}==dict(slots=170,joins=140,pips=1350,facts=270,refs=[273,248])
 print(dict(cnt),nums)
 dump(D/'checks.json',dict(counts=nums,fronts=120,backs=2,layout='Parallel 01',paper=None,selected=None,upload=None,order=None,groups=dict(cnt)))
def build():
 (HOME/'trim').mkdir(parents=True,exist_ok=True)
 with ProcessPoolExecutor(max_workers=5)as pool:z={v['id']:v for v in pool.map(extract,keys)}
 total(z);dump(HOME/'index.json',z)
 ref=KIT/'Print-at-home';ref.mkdir(exist_ok=True)
 shutil.copyfile(GUIDE,ref/GUIDE.name)
 with (KIT/'Inventory.csv').open('w',newline='')as f:
  w=csv.writer(f);w.writerow(['Deck','ID','Label','Use as','Quantity','PNG file','Back from','SHA-256'])
  for k in ['w000',*W,'l000',*L]:
   a=z[k];is_back=k.endswith('000')
   w.writerow(['Words' if k[0]=='w' else 'Lots',k,a['label'],'Deck back' if is_back else 'Front','' if is_back else 1,a['file'],'' if is_back else path(k[0]+'000').name,a['upload']])
if __name__=='__main__':build()
