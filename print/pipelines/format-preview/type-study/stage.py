"""Build only the isolated comparison. Serve the existing archive with old fragment links intact."""
from draw import *
import shutil,subprocess
old=base/'before-reading/site'
site=dest/'site'
def sha(b):return hashlib.sha256(b).hexdigest()
def prepare():
 site.mkdir(exist_ok=True);(site/'cards').mkdir(exist_ok=True)
 for p in old.glob('*.css'):shutil.copyfile(p,site/p.name)
 for name in ('library.js','viewer.js'):shutil.copyfile(old/name,site/name)
 listing=json.loads((base/'paired.json').read_text())
 def git(*args):return subprocess.check_output(['git',*args],cwd=repo)
 media=Path(git('rev-parse','--git-common-dir').decode().strip())/'lfs/objects'
 for (c,sizes,hashes),r in zip(listing,manifest,strict=True):
  assert hashes[1]==r['print_sha256']
  was=c['ext']
  target=was=='webp' or c['id'] in ('w004','w065','w006','l016')
  for i in range(2):
   name=c['id']+'-'+str(i)
   file=old/'cards'/(name+'.'+was)
   assert file.stat().st_size==sizes[i]
   output=site/'cards'/(name+'.avif')
   if target:
    oid=hashes[i]
    orig=repo/r['print'] if i else media/oid[:2]/oid[2:4]/oid
    assert sha(orig.read_bytes())==oid
    im=Image.open(orig).crop((37,37,787,1087)).convert('RGB')
    im.save(output,format='AVIF',quality=51 if i else 47,speed=5,max_threads=2)
   else:
    shutil.copyfile(file,output)
   c['ext']='avif'
 (site/'deck.js').write_text('const cards='+json.dumps([c for c,_,_ in listing],separators=(',',':'))+';\n')
 # Both existing and new entries link to the same card.
 page=(old/'index.html').read_text().replace('<span class="mastTitle">Card comparison</span>','<span class="mastTitle">Print comparison</span>').replace('<button class="notesButton plain"', '<a href="./#type-w003" id="returnType" style="color:#fbe1ad;font-size:14px;margin-left:auto;padding:8px">Type study</a><button class="notesButton plain"')
 (site/'prints.html').write_text(page)
 with (site/'library.js').open('a') as f:
  f.write("\nfunction linkStudy(){ $('returnType').href='./#type-'+(isBack(current)?'w003':current.id) }\nwindow.addEventListener('hashchange',linkStudy);linkStudy();\n")
 shutil.copyfile(dest/'checks/Mighty-Scatter.pdf',site/'Mighty-Scatter.pdf')
def web_layout():
 plan,abc=build()
 packed={}
 for k,rec in plan.items():
  packed[k]=[rec[20]['base']]+[[r['op'],r['lines']] for p,r in rec.items()]
 (site/'trials.js').write_text('const outlines='+json.dumps(abc,ensure_ascii=False,separators=(',',':'))+', trials='+json.dumps(packed,ensure_ascii=False,separators=(',',':'))+';\n')
 icons.quantize(colors=32,dither=Image.Dither.NONE).save(site/'symbols.png',optimize=True)
 print('bytes',sum(p.stat().st_size for p in site.rglob('*') if p.is_file()),[(p.name,p.stat().st_size) for p in site.glob('*') if p.is_file()])
if __name__=='__main__':
 prepare()
 web_layout()
