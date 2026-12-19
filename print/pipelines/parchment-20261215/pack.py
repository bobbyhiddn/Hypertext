"""Keep one original file for each piece of printer artwork. No resampling in this step."""
import json,hashlib,shutil,csv,collections,sys,subprocess,tempfile,zipfile,io,re
from pathlib import Path
from PIL import Image
D=Path(__file__).resolve().parent
P=D.parent
R=Path('/home/cap/Code/Hypertext/.worktrees/christmas-2026')
KIT=D/'Parchment';UP=KIT/'Upload';HOME=D/'Paper'
PRINT=KIT/'Print-at-home';GUIDE=PRINT/'Hypertext-Folding-Guide.pdf'
ORIG=P/'illustrated/fold-03/first';BASE=P/'gamecrafter-20261214'
W=['w%03d'%n for n in range(1,91)];L=['l%03d'%n for n in range(1,31)]
keys=W+L+['w000','l000']
read=lambda f:json.loads(f.read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
file_sha=lambda p:sha(p.read_bytes())
src={('w'if e['deck']=='cards'else'l')+('%03d'%e['id']):e for e in read(P/'christmas-2026/checks/deck.json')}
assert len(src)==122 and set(src)==set(keys)
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=1,ensure_ascii=False)+'\n')
def path(k):
 kind='Words'if k[0]=='w'else'Lots'
 n=int(k[1:]);parent=Path('Upload')/kind
 if not n:return parent/('Parchment-'+kind[:-1]+'-Back.png')
 first=25*((n-1)//25)+1;last=min(first+24,90 if k in W else 30)
 name=src[k]['label'].title().replace(' ','-')
 assert re.fullmatch('[a-zA-Z0-9-]+',name)
 return parent/('%03d-%03d'%(first,last))/('Parchment-%s-%03d-%s.png'%(kind[:-1],n,name))
def rgb(p):
 with Image.open(p)as im:
  assert im.mode=='RGB'
  return im.copy()
def verify(k,data):
 e=src[k];f=R/e['print']
 assert sha(f.read_bytes())==e['print_sha256']and file_sha(R/e['source'])==e['source_sha256']
 assert data==(D/'printA/export'/(k+'.png')).read_bytes()==(D/'printB/export'/(k+'.png')).read_bytes()
 if k not in W:assert data==f.read_bytes()and sha(data)==e['print_sha256']
 im=Image.open(io.BytesIO(data));assert im.format=='PNG'and im.size==(825,1125)and im.mode=='RGB'
 im.load()
 z=dict(label=e['label'],file=path(k).as_posix(),sha256=sha(data),pixels=sha(im.tobytes()),unchanged=(data==f.read_bytes()))
 if k in W:
  t=read(D/f'printA/checks/{k}.json')
  assert t==read(D/f'printB/checks/{k}.json')and t['master']==e['source_sha256']
  assert file_sha(D/f'printA/native/{k}.png')==t['native_digest']
  assert all(abs(d-300)<.02 for d in im.info['dpi'])
  assert all(u[2]>=u[3]for u in t['geometry']['spacing'])
  assert all(not r['missed']and all(r[x][0]<=r[x][1]for x in ('native','print'))for r in t['checks'])
  assert all(a['scale']==1.2 for ln in t['ability']for a in ln) and t['gain']==20
  assert im.crop((0,472,825,1007)).tobytes()==rgb(D/f'printA/frame/{k}.png').crop((0,472,825,1007)).tobytes()
  z.update(ability=t['card']['ABILITY_TEXT'],facts=len(t['card']['TRIVIA_BULLETS']),refs=t['references'],checks=len(t['checks']),axis=t['geometry']['axis'])
 return z
def build():
 KIT.mkdir();PRINT.mkdir();HOME.mkdir()
 manifest={}
 with (KIT/'Inventory.csv').open('w',newline='') as f:
  writer=csv.writer(f);writer.writerow(['Deck','ID','Label','Use as','Quantity','PNG file','Back from','SHA-256'])
  for k in ['w000',*W,'l000',*L]:
   upload=KIT/path(k);upload.parent.mkdir(parents=True,exist_ok=True)
   # Lots and both backs always come directly from the inventory path.
   source=(D/f'printA/export/{k}.png')if k in W else (R/src[k]['print'])
   shutil.copyfile(source,upload)
   z=manifest[k]=verify(k,upload.read_bytes())
   back=k.endswith('000')
   writer.writerow(['Words'if k[0]=='w'else'Lots',k,z['label'],'Deck back' if back else 'Front',''if back else 1,z['file'],''if back else path(k[0]+'000').name,z['sha256']])
 groups=collections.Counter(str(path(k).parent)for k in W+L)
 assert [groups[k]for k in sorted(groups)]==[25,5,25,25,25,15]
 assert len({z['sha256']for z in manifest.values()})==len({z['pixels']for z in manifest.values()})==122
 assert sum(manifest[k]['unchanged'] for k in keys)==32
 totals=dict(fronts=120,backs=2,reference_studies=4,lot_originals=31,word_pips=90*15,groups=dict(groups),facts=sum(manifest[k]['facts']for k in W),references=[sum(manifest[k]['refs'][i]for k in W)for i in range(2)],contrast=sum(manifest[k]['checks']for k in W),paper=None,selection=None)
 assert totals['facts']==270 and totals['references']==[273,248]
 dump(D/'checks.json',totals);dump(HOME/'index.json',manifest)
 print(totals)
if __name__=='__main__':build()
