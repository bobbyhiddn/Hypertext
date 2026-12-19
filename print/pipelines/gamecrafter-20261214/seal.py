from pack import *
from html.parser import HTMLParser
import zipfile,subprocess
class Local(HTMLParser):
 def __init__(self):
  super().__init__(); self.options=0;self.local=[];self.batches=[]
 def handle_starttag(self,tag,attrs):
  if tag=='option':self.options+=1
  for key,value in attrs:
   if key not in ['src','href']:continue
   if value.startswith(('https://','http://127.0.0.1:7778/hypertext/')):continue
   p=(KIT/value).resolve()
   assert p.exists()and p.is_relative_to(KIT),value
   self.local.append(value)
   if p.is_dir():self.batches.append(p)
name=D/'Hypertext-Parallel-01.zip'
def validate():
 test=Local();test.feed((KIT/'START-HERE.html').read_text());test.close()
 assert test.options==120 and len(test.batches)==len(set(test.batches))==6
 assert [len(list(d.glob('*.png'))) for d in test.batches]==[25,25,25,15,25,5]
 assert (KIT/'Print-at-home'/GUIDE.name).read_bytes()==GUIDE.read_bytes()
 subprocess.run(['node','viewer-test.cjs'],cwd=D,check=True)
 with (KIT/'Inventory.csv').open() as f:r=list(csv.DictReader(f))
 assert len(r)==122
 assert len(set(row['PNG file'].casefold() for row in r))==122
 assert sorted(row['ID']for row in r)==sorted(keys)
 for row in r:
  k=row['ID']
  fn=path(k)
  assert fn.as_posix()==row['PNG file'] and (KIT/fn).read_bytes()==(B/(k+'.png')).read_bytes()
  assert file_sha(KIT/fn)==row['SHA-256']
  if row['Use as']=='Deck back':assert k in ['w000','l000'] and not row['Quantity']
  else:assert row['Quantity']=='1' and row['Back from']==path(k[0]+'000').name
 assert len(list(UP.rglob('*.png')))==122
 assert b'HX01-Word-Back.png' in (KIT/'START-HERE.html').read_bytes()
 print(test.options,'front choices',len(test.local),'local links, six batches verified')
def archive():
 validate()
 allowed={path(k) for k in keys}|{Path('Print-at-home')/GUIDE.name,Path('Print-at-home/Check-one-sheet.pdf'),Path('Inventory.csv'),Path('ORDER.txt'),Path('START-HERE.html')}
 files=[p for p in sorted(KIT.rglob('*')) if p.is_file() and p.name!='SHA256SUMS']
 assert {p.relative_to(KIT)for p in files}==allowed
 m=KIT/'SHA256SUMS'
 m.write_text(''.join(file_sha(p)+'  '+str(p.relative_to(KIT))+'\n'for p in files))
 subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=KIT,check=True)
 with zipfile.ZipFile(name,'x',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for p in files+[m]:
   info=zipfile.ZipInfo(str(p.relative_to(D)),date_time=(2026,12,14,20,0,0));info.external_attr=0o100600<<16;info.compress_type=zipfile.ZIP_DEFLATED
   z.writestr(info,p.read_bytes())
 with zipfile.ZipFile(name)as z:
  assert z.testzip()==None and len(set(z.namelist()))==128
  for p in files+[m]:assert p.read_bytes()==z.read(str(p.relative_to(D)))
 print(name.name,name.stat().st_size,'bytes,',len(files)+1,'files, contents match')
if __name__=='__main__':archive()
