"""Clean builds and independent comparisons. The private web files are separate from proof records."""
from sprites import *
from archive import archive,size,entries,REF
from collections import defaultdict
import shutil
def geom():
    regs=defaultdict(list)
    for k in K:
        for i in range(1,11):
            m=make(i,k)
            regs[i].append(tuple(m['rules']))
            for x,y,r,b in m['rules']:assert (x==r)!=(y==b)
    assert all(len(set(v))==1 for v in regs.values())
    assert len(set(v[0] for v in regs.values()))==10
def inventory(p):
    return {a.relative_to(p).as_posix():sha(a.read_bytes()) for a in entries(p)}
def build(folder):
    p=D/folder
    p.mkdir(exist_ok=False)
    site=p/'assets';run=p/'registration'
    create(site,run)
    oldlist=archive(site,52)
    (p/'archive.json').write_text(json.dumps(oldlist,indent=2))
    print('room',8388608-size(site));assert 8388608-size(site)>24000
    (p/'manifest.json').write_text(json.dumps(inventory(p),sort_keys=True,indent=1))
    return p
if __name__=='__main__':
    geom()
    a,b=map(build,sys.argv[1:3])
    assert inventory(a)==inventory(b)
    print('matched',len(inventory(a)),sha((a/'manifest.json').read_bytes()))
