"""From Hypertext-Game run python3 .../run_trials.py 50. No writes to game."""
import csv, io, subprocess, sys
from pathlib import Path
base = Path(__file__).resolve().parent
n=int(sys.argv[1])
branch=sys.argv[2]
assert branch in ('table','raw')
assert n>0
assert subprocess.check_output(['git','rev-parse','--short=7','HEAD'],text=True).strip()=='c23a33e'
for f in ('cards.lua','lots.lua'):
    assert Path('data',f).read_bytes()==(base.parent/f).read_bytes()
subprocess.run([sys.executable,str(base/'variants.py')],check=True)
cols='mode policy seats seed status turns pages awards spent closed first firstpg twos same streak chapter deal'.split()
rows=[]
starts={}
for mode in ('kit','single','wreath'):
    p=subprocess.run(['lua5.1',str(base/'trial.lua'),mode,str(n),branch],text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=450)
    if p.returncode: print(p.stderr[-600:],p.stdout.splitlines()[-1][:70] if p.stdout else 'no rows'); p.check_returncode()
    batch=list(csv.DictReader(io.StringIO(p.stdout),fieldnames=cols))
    assert len(batch)==n*10
    for r in batch:
        assert r['mode']==mode and r['status'] in ('done','limit','rescore')
        key=(r['policy'],r['seats'],r['seed'])
        assert r['deal']==starts.setdefault(key,r['deal']) and len(r['deal'])>=200
        assert 0<=int(r['spent'])<=int(r['awards'])<=3
        if branch=='table': assert r['status']!='rescore'
        assert r['status']!='done' or r['closed']=='3'
        if mode!='wreath':assert int(r['spent'])==0
    rows.extend(batch)
assert len(starts)==n*10
out=base/('trials-%s-%s.csv'%(branch,n))
with out.open('w') as f:
    w=csv.DictWriter(f,fieldnames=cols)
    w.writeheader()
    w.writerows(rows)
print(len(rows),'games. Verified identical first deals by policy, seats and seed. All focused cases passed.')
for mode in ('kit','single','wreath'):
    for pol in ('heuristic','random'):
        b=[r for r in rows if r['mode']==mode and r['policy']==pol]
        a=[r for r in b if r['status']=='done']
        print(mode,pol,'rescores',sum(r['status']=='rescore' for r in b),len(a),'of',len(b),'finished;',sum(int(r['spent']) for r in b),'trades;',sum(int(r['streak'])>=3 for r in b),'3+ same-size streaks')

