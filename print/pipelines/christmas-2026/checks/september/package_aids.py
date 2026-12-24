"""Coordinate the four immutable files with the September notes and supplements."""
from pathlib import Path
from hashlib import sha256
import re,json,subprocess,csv
T=Path(__file__).resolve().parent
D=T.parents[1]
def sha(p):return sha256(p.read_bytes()).hexdigest()
def old(p):
    return {s.split(None,1)[1].lstrip('*'):s.split(None,1)[0] for s in p.read_text().splitlines() if s}
base=old(T/'baseline/SHA256SUMS')
assert len(base)==8
add=['Hypertext-First-Turn.pdf','Hypertext-Print-Check.pdf']
doc=['Play-notes.md','README.md']
for f,h in base.items():
    if f in doc:
        assert sha(T/'baseline'/f)==h
        assert sha(D/f) in (h,sha(T/f)),f
    else: assert sha(D/f)==h,f
for f in add: assert not (D/f).exists() or sha(T/f)==sha(D/f),f
for f in doc+['checks/september/Comparison.md']:
    src=T/f if f in doc else D/f
    for dest in re.findall(r'\]\(([^)]+)\)',src.read_text()):
        if dest.startswith("https://"): continue
        link=(D/f).parent/dest
        if dest in add:link=T/dest
        assert link.is_file() and link.stat().st_size>0,link
print("All local links resolved. Unchanged baseline data, print files, table guide and reference.")
a=list(csv.DictReader((T/'trials-table-50.csv').open()))
for m,p,x,y,z,u in [('kit','heuristic',246,28.34,4.85,0),('single','heuristic',81,25.05,3.68,0),('wreath','heuristic',245,27.20,4.93,361),('kit','random',245,25.64,2.16,0),('single','random',245,24.55,2.06,0),('wreath','random',244,25.49,2.09,198)]:
    b=[r for r in a if r['mode']==m and r['policy']==p]
    c=[r for r in b if r['status']=='done']
    assert len(b)==250 and len(c)==x
    assert abs(sum(int(r['turns']) for r in c)/x-y)<.0051
    assert abs(sum(int(r['pages']) for r in c)/x-z)<.0051
    assert sum(int(r['spent']) for r in b)==u
    print(m,p,len(c),y,z,u)
assert (T/'verify-aids.txt').read_text().strip().endswith('PASS')
assert '100 passed, 0 failed' in (T/'rules.txt').read_text()
assert (T/'teach.txt').read_text().count('PASS')==5
assert len([r for r in a if r['mode']=='single' and r['policy']=='heuristic' and int(r['streak'])>=3])==159
evidence=['Comparison.md','trial.lua','run_trials.py','variants.py','summarize.py','summary.txt','by-seat.txt','trials-raw-50.csv','trials-table-50.csv','teach.lua','teach.txt','tie.lua','tie-table.txt','tie-raw.txt','build_aids.py','verify_aids.py','verify-aids.txt','rules.txt','002-gate.json','003-gate.json','038-gate.json','package_aids.py']
extras=['checks/september/'+f for f in evidence]
assert all((D/f).is_file() for f in extras)
print('Proof files and supporting evidence present.')
def stage(f,data):
    p=D/f
    temp=p.with_name(p.name+'.september.tmp')
    temp.write_bytes(data)
    assert temp.read_bytes()==data
    temp.replace(p)
import sys
if '--finish' in sys.argv:
    assert set(old(D/'SHA256SUMS')) in [set(base),set([*base,*add,*extras])]
    for f in add+doc:stage(f,(T/f).read_bytes())
    stage('SHA256SUMS',''.join(sha(D/f)+'  '+f+'\n' for f in [*base,*add,*extras]).encode())
    subprocess.run(['sha256sum','--check','--quiet','SHA256SUMS'],check=True,cwd=D)
    for f in base.keys()-set(doc):assert sha(D/f)==base[f]
    print('Coordinated kit verified.',len(old(D/'SHA256SUMS')),'entries')

