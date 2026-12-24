"""Check the local artifact, rollback kit and served bytes. No service writes."""
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import quote
from hashlib import sha256
from collections import Counter
import sys,json
home=Path(__file__).resolve().parent
mode=sys.argv[1]
kit=mode=='kit'
root=Path('/home/cap/deliveries/beltbattles/store/kit') if kit else home/'site'
base='http://127.0.0.1:7778/'+('bb-storeart' if kit else 'hypertext')+'/'
files=[p for p in sorted(root.rglob('*')) if p.is_file()]
assert all(not p.is_symlink() for p in root.rglob('*'))
assert all(not any(part.startswith('.') for part in p.relative_to(root).parts) for p in files)
assert (root/'index.html').is_file()
size=sum(p.stat().st_size for p in files)
assert size<=8*1024*1024 and len(files)<=512
if not kit:
    d=json.loads((home/'paired.json').read_text())
    manifest=json.loads((root/'deck.js').read_text().strip().removeprefix("const cards=").removesuffix(';'))
    assert len(manifest)==122 and manifest==[c for c,sizes,hashes in d]
    assert len({c['id'] for c in manifest})==122
    assert len({x for _,_,hashes in d for x in hashes})==244
    x={c['id']:[c,n] for n,c in enumerate(manifest)}
    original=json.loads((home.parent/'christmas-2026/checks/deck.json').read_text())
    expected={'read-data.js','read.js','read.css','index.html','style.css','stage.css','mobile.css','deck.js','viewer.js','library.js'}
    for (c,sizes,hashes),row in zip(d,original,strict=True):
        assert hashes[1]==row['print_sha256']
        assert c['id']==('w' if row['deck']=='cards' else 'l')+str(row['id']).zfill(3)
        assert not row['id'] or row['label']==c['name']
        for i,s in enumerate(sizes):
            fn='cards/{}-{}.{}'.format(c['id'],i,c['ext'])
            assert (root/fn).stat().st_size==s
            expected.add(fn)
    assert expected=={str(p.relative_to(root)) for p in files}
    print('Matched all card names, source hashes and image sizes')
lines=[]
for f in files:
    rel=str(f.relative_to(root))
    data=f.read_bytes()
    if mode in ['kit','served']:
        with urlopen(base+('' if rel=='index.html' else quote(rel)),timeout=10) as r:
            live=r.read()
            assert r.status==200 and live==data,(rel,r.status,len(live),len(data))
            if rel=='index.html':print('CSP:',r.headers.get('Content-Security-Policy'))
    lines.append(sha256(data).hexdigest()+'  '+rel)
(home/'checks'/(mode+'.sha256')).write_text('\n'.join(lines)+'\n')
print('PASS',mode,root,len(files),size,'bytes',Counter(p.suffix for p in files))
