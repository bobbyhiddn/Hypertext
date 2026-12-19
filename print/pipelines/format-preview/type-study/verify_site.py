from pathlib import Path
import urllib.request,hashlib,json,sys
from urllib.parse import quote
from PIL import Image
root=Path('site');remote=sys.argv[-1]=='served';url='http://127.0.0.1:7778/hypertext/'
files=sorted(root.rglob('*'))
manifest=json.loads((root/'deck.js').read_text().strip().removeprefix('const cards=').removesuffix(';'))
baseline=json.loads(Path('../paired.json').read_text())
assert [(c['id'],c['name']) for c in manifest]==[(c['id'],c['name']) for c,_,_ in baseline]
images={'cards/'+e['id']+'-'+str(i)+'.'+e['ext'] for e in manifest for i in range(2)}
assert len(images)==244
expect=images|set('index.html study.css study.js trials.js deck.js symbols.png Mighty-Scatter.pdf prints.html library.js viewer.js style.css stage.css mobile.css'.split())
lines=[];size=0;missing=expect.copy()
for f in files:
 assert not f.is_symlink() and not f.name.startswith('.')
 if not f.is_file(): continue
 name=f.relative_to(root).as_posix();missing.remove(name)
 data=f.read_bytes();size+=len(data)
 if name in images:
  im=Image.open(f);im.load()
  assert im.size in [(750,1050),(560,784)]
 if remote:
  with urllib.request.urlopen(url+('' if name=='index.html' else quote(name)),timeout=15) as r:
   assert r.status==200 and r.read()==data,name
   if name in ('index.html','Mighty-Scatter.pdf','trials.js'):print(name,r.headers.get('Content-Type'),r.headers.get('Content-Disposition'))
 lines.append(hashlib.sha256(data).hexdigest()+'  '+name)
assert not missing and len(lines)<=512 and size<=8388608
buf='\n'.join(lines)+'\n'
if remote:assert Path('checks/staged.sha256').read_text()==buf
Path('checks/'+('live' if remote else 'staged')+'.sha256').write_text(buf)
print('PASS',len(lines),size,'served' if remote else 'staged','including 244 matched card images')
