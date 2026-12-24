from pathlib import Path
import io, hashlib, json, zipfile, shutil
from PIL import Image
D=Path(__file__).resolve().parent
P=D.parent
R=Path('/home/cap/Code/Hypertext/.worktrees/christmas-2026')
F=P/'format-preview'
def sha(b):return hashlib.sha256(b).hexdigest()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b
 else:p.write_bytes(b)
rows=json.loads((P/'christmas-2026/checks/deck.json').read_text())
lots={e['id']:e for e in rows if e['deck']=='lots'}
assert set(lots)==set(range(31))
results={};diff=[];files={}
for i,e in sorted(lots.items()):
 data=(R/e['print']).read_bytes()
 assert sha(data)==e['print_sha256'] and sha((R/e['source']).read_bytes())==e['source_sha256']
 im=Image.open(io.BytesIO(data));assert im.format=='PNG' and im.size==(825,1125)
 name=('Back' if not i else '001-025' if i<=25 else '026-030')+'/'+Path(e['print']).name
 other=P/f'gamecrafter-20261214/margin02/l{i:03}.png'
 if im.convert('RGB').tobytes()!=Image.open(other).convert('RGB').tobytes():diff.append(i)
 files['Lots/'+name]=data
 save(D/'Lots'/name,data)
 results[name]=e
assert len(files)==31
z=D/'Hypertext-Original-Lots.zip'
with zipfile.ZipFile(z,'w') as a:
 for n,data in sorted(files.items()):a.writestr(zipfile.ZipInfo(n),data)
with zipfile.ZipFile(z) as a:
 assert sorted(a.namelist())==sorted(files) and not a.testzip()
 for n,b in files.items():assert a.read(n)==b==(D/n).read_bytes()
save(D/'originals.json',(json.dumps(results,sort_keys=True,indent=2)+'\n').encode())
print('originals checked',len(results),'previous different pixels',diff,'zip',z.stat().st_size,sha(z.read_bytes())[:12])
for name in ['SCATTER','SPEAK','PELEG','MIGHTY']:
 path=F/('mighty-study-01/v2' if name=='MIGHTY' else 'wordy-study-01/proof')/(name+'.png')
 data=path.read_bytes()
 if name!='MIGHTY':
  retained=Path('/home/cap/.hermit/primes/cap/prime-media')/('sha256-'+sha(data)+'.png')
  assert data==retained.read_bytes()
 print(name,Image.open(path).size,sha(data)[:16])
 save(D/'Word-references'/(name+'.png'),data)
