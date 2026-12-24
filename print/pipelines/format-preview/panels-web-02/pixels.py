"""Atlas of the finished print comparison. Never typeset or reconstruct text in the browser."""
from pathlib import Path
import hashlib,json,re,sys,subprocess,shutil
from PIL import Image,ImageChops
base=Path(__file__).resolve().parent
F=base.parent;D=F/'deck-03';B=F/'box-02';T=F/'template-02'
src=base/'src';dest=base/'site'
orig=F/'original-type/site';pins0=F/'original-type/checks/published.sha256'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def require(ok,*why):
 if not ok:raise ValueError(*why)
def verify0(folder):
 files=[p for p in folder.rglob('*') if p.is_file()]
 expected={n:v for v,n in [l.split('  ') for l in pins0.read_text().splitlines()]}
 require(len(expected)==258 and len([k for k in expected if k.startswith('cards/')])==244)
 for k,v in expected.items():require(digest(folder/k)==v,k)
 require(not any(x.is_symlink() for x in folder.rglob('*')))
 return len(files),sum(p.stat().st_size for p in files)
def trim(k,g,v):
 stem=k+'-'+(str(g)+v if v else 'original')
 pic=Image.open(B/'trial01'/(stem+'.png')).convert('RGB')
 keys=read(B/f'print03/index-{g}.json')
 require(hashlib.sha256(pic.tobytes()).hexdigest()==next(a['sha'] for a in keys if a['stem']==stem))
 return pic
def atlas(k,s):
 # MIGHTY. 2×3 ability boxes and 3 shared verse boxes. All other pixels are Christmas.
 r=trim(k,15,'')
 w=round(636*s);h=round(140*s)
 atlas=Image.new('RGB',(3*w,3*h))
 for j,v in enumerate('DEF'):
  a=trim(k,15,v);b=trim(k,20,v)
  require(ImageChops.difference(a,b).getbbox()[3]<=572)
  for i,m in enumerate([a,b,a]):
   diff=ImageChops.difference(r,m);diff.paste((0,0,0),(60,432,696,712))
   require(not diff.getbbox(),k,diff.getbbox())
   top=432 if i<2 else 572
   atlas.paste(m.crop((60,top,696,top+140)).resize((w,h),Image.Resampling.LANCZOS),(w*j,h*i))
 return atlas
if __name__=='__main__':
 print(verify0(orig))
 for s in [1,.86,.74,.63,.55,.5]:
  a=atlas('w003',s)
  print(s,a.size)
  for quality in (28,38,48):
   p=base/'work'/f'{s}-{quality}.avif'
   a.save(p,quality=quality,speed=5,max_threads=2)
   print(quality,p.stat().st_size)
