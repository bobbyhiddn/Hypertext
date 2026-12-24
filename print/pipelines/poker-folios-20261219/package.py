from pathlib import Path
import json,hashlib,zipfile,io
from PIL import Image
d=Path(__file__).resolve().parent
check=json.loads((d/'checks/verified.json').read_text())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for f,sha in check['pdfs'].items():assert digest(d/f)==sha
assets=[d/'START-HERE.txt',d/'Hypertext-Folded.jpg']
for k,row in sorted(check['files'].items()):
 p=d/'Upload'/k
 assert digest(p)==row['upload_sha256']
 assets.append(p)
assert len(assets)==6 and len(check['panels'])==16
zipname=d/'Hypertext-Poker-Folios.zip'
with zipfile.ZipFile(zipname,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for p in assets:
  entry=zipfile.ZipInfo(p.relative_to(d).as_posix(),date_time=(2026,12,19,0,0,0))
  entry.external_attr=0o100644<<16
  z.writestr(entry,p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(zipname) as z:
 assert z.testzip() is None
 assert z.namelist()==[p.relative_to(d).as_posix() for p in assets]
 for p in assets:
  b=z.read(p.relative_to(d).as_posix());assert b==p.read_bytes()
  if p.suffix=='.png':assert Image.open(io.BytesIO(b)).size==(3075,1125)
 print(z.namelist())
allfiles=assets+[d/x for x in check['pdfs']]+[zipname]+sorted(d.glob('*.py'))+[d/'README.md',d/'checks/verified.json',d/'checks/layout.json']
(d/'SHA256SUMS').write_text(''.join(digest(p)+'  '+p.relative_to(d).as_posix()+'\n' for p in allfiles))
print('All four printer images intact. Package and proofs in bytes')
for p in [zipname,d/'Hypertext-Folded.jpg',d/'Hypertext-Read.pdf',d/'Hypertext-Fold-Test.pdf']:print(p.name,p.stat().st_size)
