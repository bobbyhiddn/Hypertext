from pack import *
from folded import verify as guide_check
from paper import verify as paper_check,FULL,SIZE
from html.parser import HTMLParser
name=D/'Hypertext-Parchment.zip'
class Links(HTMLParser):
 def __init__(self):
  super().__init__();self.opts=0;self.dirs=[]
 def handle_starttag(self,tag,attrs):
  d=dict(attrs)
  if tag=='option':self.opts+=1
  for t in ('src','href'):
   if t not in d:continue
   fn=d[t]
   if fn.startswith('https://'):
    assert tag=='a'and fn.startswith(('https://www.thegamecrafter.com/','https://help.thegamecrafter.com/'))
    continue
   p=(KIT/fn).resolve()
   assert p.is_relative_to(KIT)and p.exists(),fn
   if p.is_dir():self.dirs.append(len(list(p.glob('*.png'))))
def validated():
 viewer=(KIT/'START-HERE.html').read_text()
 assert not any(s in viewer for s in ['@@','Parallel','HX01','127.0.0.1','workbench'])
 t=Links();t.feed(viewer);t.close()
 assert t.dirs==[25,25,25,15,25,5]and t.opts==120,(t.dirs,t.opts)
 subprocess.run(['node','viewer-test.cjs'],cwd=D,check=True)
 f={KIT/path(k)for k in keys}|{GUIDE,SIZE,KIT/'ORDER.txt',KIT/'START-HERE.html',KIT/'Inventory.csv'}
 assert len(f)==127 and f=={p for p in KIT.rglob('*')if p.is_file()and p.name!='SHA256SUMS'}
 with (KIT/'Inventory.csv').open() as csvfile:rows=list(csv.DictReader(csvfile))
 assert len(rows)==122 and set(z['ID'] for z in rows)==set(keys)
 manifest=read(HOME/'index.json')
 for r in rows:
  k=r['ID']
  assert r['PNG file']==path(k).as_posix() and file_sha(KIT/path(k))==r['SHA-256']==manifest[k]['sha256']
  if k.endswith('000'):assert not r['Quantity'] and r['Use as']=='Deck back'
  else:assert r['Quantity']=='1' and r['Back from']==path(k[0]+'000').name
 check=read(HOME/'verified.json')
 assert file_sha(FULL)==check['deck']['pdf']and file_sha(SIZE)==check['size']['pdf']and file_sha(GUIDE)==check['guide']['guide']
 assert check['deck']['placement_count']==240 and check['size']['placement_count']==8 and len(check['guide']['checks'])==11
 return sorted(f)
def create():
 files=validated()
 m=KIT/'SHA256SUMS'
 m.write_text(''.join(file_sha(f)+'  '+str(f.relative_to(KIT))+'\n' for f in files))
 with zipfile.ZipFile(name,'x',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for f in files+[m]:
   info=zipfile.ZipInfo(str(f.relative_to(D)),date_time=(2026,12,14,22,0,0))
   info.external_attr=0o100600<<16;info.compress_type=zipfile.ZIP_DEFLATED
   z.writestr(info,f.read_bytes())
def check():
 files=validated()+[KIT/'SHA256SUMS']
 manifest=read(HOME/'index.json')
 subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=KIT,check=True)
 with zipfile.ZipFile(name)as z:
  assert not z.testzip()
  assert len(z.namelist())==len(files)==128 and set(z.namelist())=={str(f.relative_to(D))for f in files}
  for f in files:assert z.read(str(f.relative_to(D)))==f.read_bytes()
  for k in keys:
   data=z.read(str((KIT/path(k)).relative_to(D)))
   assert verify(k,data)==manifest[k]
   if k.startswith('l'):
    assert data==(R/src[k]['print']).read_bytes()
    assert sha(data)==src[k]['print_sha256']
    with zipfile.ZipFile(P/'restored-20261215/Hypertext-Original-Lots.zip')as original:
     member,=[t for t in original.namelist()if Path(t).name==Path(src[k]['print']).name]
     assert original.read(member)==data
 print('ZIP checked',name.stat().st_size,'bytes',len(files),'entries, all 122 PNGs verified including 31 untouched Lots')
if __name__=='__main__':
 if '--create'in sys.argv:create()
 check()
 if '--paper'in sys.argv:
  record=read(HOME/'verified.json')
  assert guide_check()==record['guide']and paper_check(SIZE)==record['size']and paper_check(FULL)==record['deck']
