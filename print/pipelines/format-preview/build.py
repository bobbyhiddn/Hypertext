from pathlib import Path
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
import subprocess,io,json,hashlib
from functools import partial
root=Path(__file__).resolve().parent
out=root/'site'
repo=Path('/home/cap/Code/Hypertext/.worktrees/christmas-2026')
checks=root.parent/'christmas-2026/checks'
rows=json.loads((checks/'deck.json').read_text())
assert len(rows)==122
def git(*args):return subprocess.check_output(['git',*args],cwd=repo)
def sha(buf):return hashlib.sha256(buf).hexdigest()
media=Path(git('rev-parse','--git-common-dir').decode().strip())/'lfs/objects'
def build(row):
 n=row['id']
 key=('w' if row['deck']=='cards' else 'l')+f'{n:03d}'
 name=row['label'] if n else ('WORD BACK' if key[0]=='w' else 'LOT BACK')
 path=row['print']
 oid=git('show','66980122:'+path).decode().split("sha256:")[1].split()[0]
 old=(media/oid[:2]/oid[2:4]/oid).read_bytes()
 new=(repo/path).read_bytes()
 assert sha(old)==oid and sha(new)==row['print_sha256'] and new!=old
 feature=key in ['w002','w003','w038','l002','l027','w000','l000']
 rec={'id':key,'name':name}
 sizes=[]
 for index,data in enumerate([old,new]):
  im=Image.open(io.BytesIO(data))
  assert im.size==(825,1125)
  im=im.crop((37,37,787,1087)).convert("RGB")
  w,q,fmt=(750,81,'webp') if feature else (560,40,'avif')
  fname=f'{key}-{index}.{fmt}'
  file=out/'cards'/fname
  img=im if w==750 else im.resize((w,w*7//5),Image.Resampling.LANCZOS)
  if fmt=='webp':img.save(file,quality=q,method=5)
  else:img.save(file,quality=q,speed=6,max_threads=1)
  with Image.open(file) as final:
   final.load()
   assert final.size==(w,w*7//5)
  sizes.append(file.stat().st_size)
  rec['ext']=fmt
 return rec,sizes,[oid,row['print_sha256']]
with ThreadPoolExecutor(6) as pool:
 built=list(pool.map(build,rows))
assert len({v[0]['id'] for v in built})==122
(root/'paired.json').write_text(json.dumps(built,indent=1))
(out/'deck.js').write_text('const cards='+json.dumps([v[0] for v in built],separators=(',',':'))+';\n')
print(sum(sum(v[1]) for v in built), 'bytes for 244 images', [(v[0]['id'],v[1]) for v in built if v[0]['ext']=='webp'])
print([r[0]['name'] for r in built if r[0]['id'].startswith('l')])

