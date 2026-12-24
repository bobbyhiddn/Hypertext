from regions import *
import shutil,subprocess,re
dest=base/'site'
src=base/'src'
orig=F/'original-type/site'
pins0=F/'original-type/checks/published.sha256'
def verify0(folder):
 files=[p for p in folder.rglob('*') if p.is_file()]
 expected={n:v for v,n in [l.split('  ') for l in pins0.read_text().splitlines()]}
 require(len(expected)==258 and len([k for k in expected if k.startswith('cards/')])==244)
 for k,v in expected.items():require(digest(folder/k)==v,k)
 require(not any(x.is_symlink() for x in folder.rglob('*')))
 return len(files),sum(p.stat().st_size for p in files)
def compile_page():
 verify0(orig)
 if not dest.exists():shutil.copytree(orig,dest)
 verify0(dest)
 data=readback['pdf']
 digests=[[v['bytes'],v['sha256']] for k,v in sorted(data.items())]
 for k,v in data.items():require(digest(T/'paper01'/k)==v['sha256'])
 atlas,packed=table(.68)
 raw=(src/'display.js').read_text().replace('/*IMPORT*/',(src/'import.js').read_text())
 source=raw.replace('HASHES',json.dumps(digests)).replace('DATA',json.dumps(packed))
 small=subprocess.check_output(['terser','--compress','--mangle'],input=source.encode())
 (dest/'panels.js').write_bytes(small)
 html=(src/'panels.html').read_text()
 (dest/'panels.html').write_text(re.sub(r'>\s+<','><',html).strip())
 for q in range(45,25,-1):
    atlas.save(dest/'types.avif',quality=q,speed=4,max_threads=1)
    count,size=verify0(dest)
    if size<=8388608:break
 print('candidate',count,size,'free',8388608-size,'q',q,[(p.name,p.stat().st_size) for p in dest.glob('*') if p.name in ('types.avif','panels.html','panels.js')])
 require(q>=27 and count==261 and size<=8388608,'pack limits')
if __name__=='__main__':compile_page()
