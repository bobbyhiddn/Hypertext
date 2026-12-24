from pathlib import Path
from hashlib import sha256
from urllib.request import urlopen
from urllib.error import HTTPError
import sys
root=Path('site')
live=len(sys.argv)>1 and sys.argv[1]=='served'
url='http://127.0.0.1:7778/hypertext/'
old={p.relative_to('restored/site').as_posix():p for p in Path('restored/site').rglob('*') if p.is_file()}
assert len(old)==252
files={p.relative_to(root).as_posix():p for p in root.rglob('*') if p.is_file()}
assert set(files)==set(old)|set('lettering.html lettering.css lettering.js letters.avif placement.js history-link.js'.split())
assert all(files[k].read_bytes()==v.read_bytes() for k,v in old.items() if not k.endswith('.html'))
assert len(files)<=512 and not any(p.is_symlink() for p in root.rglob('*'))
size=sum(p.stat().st_size for p in files.values());assert size<=8*1024**2
lines=[]
for k,p in sorted(files.items()):
 data=p.read_bytes()
 if live:
  with urlopen(url+('' if k=='index.html' else k),timeout=10) as r:assert r.status==200 and data==r.read(),k
 lines.append(sha256(data).hexdigest()+'  '+k+'\n')
if live:
 for k in 'Mighty-Scatter.pdf Hypertext-Type-Proof.pdf study.js study.css trials.js symbols.png'.split():
  try:r=urlopen(url+k)
  except HTTPError as e:assert e.code in (404,410)
  else:raise AssertionError(k)
 assert ''.join(lines)==Path('checks/candidate.sha256').read_text()
Path('checks/'+('published' if live else 'candidate')+'.sha256').write_text(''.join(lines))
print('Checked',len(files),size,'bytes, 244 unchanged comparison images, live' if live else 'bytes, local')
