"""Paired checks. Run in any cwd, after run_trials.py 50 table and 50 raw."""
import csv,statistics as st
from pathlib import Path
T=Path(__file__).resolve().parent
def load(which):
    ds=list(csv.DictReader((T/f'trials-{which}-50.csv').open()))
    out={}
    for r in ds:
        for k in r.keys()-{'policy','mode','deal','status'}:r[k]=int(r[k])
        key=r['mode'],r['policy'],r['seats'],r['seed']
        assert key not in out and 2<=r['seats']<=6 and 1<=r['seed']<=50
        assert r['first']<=25*r['seats'] and r['first']>0 and r['same']<=r['twos']
        assert r['firstpg']<=r['pages'] and 0<=r['closed']<=3
        out[key]=r
    assert len(out)==1500
    return out
def fmt(v):return '%.2f'%st.mean(v) if v else '—'
def avg(ds,name):return fmt([r[name] for r in ds])
def count(ds,name):return sum(r[name] for r in ds)
def done(r):return r['status']=='done'
raw,a=load('raw'),load('table')
for k,r in raw.items():
    t=a[k]
    assert r['deal']==t['deal']
    if r['status']!='rescore':assert r==t,(k,r['status'],t['status'])
    else:assert r['closed']==t['closed']==3 and r['pages']==t['pages']
print("Matched first deals and unaffected raw trajectories. All limits are per Chapter, 25 turns per seat.")
print('policy mode n done limits through3 turnsDone pagesDone firstCappedTurns firstPages firstClosed trades awards streak3+ max rawDone rawRescored')
lines=[]
for pol in ['heuristic','random']:
    for m in ['kit','single','wreath']:
        for n in [0,2,3,4,5,6]:
            keys=[k for k in a if k[0:2]==(m,pol) and (not n or k[2]==n)]
            ds=[a[k] for k in keys]
            base=[raw[k] for k in keys]
            good=list(filter(done,ds))
            row=[pol,m,n or 'all',len(good),len(ds)-len(good),sum(r['closed']==3 for r in ds),
                avg(good,'turns'),avg(good,'pages'),avg(ds,'first'),avg(ds,'firstpg'),
                sum(r['closed']>0 for r in ds),count(ds,'spent'),count(ds,'awards'),
                sum(r['streak']>=3 for r in ds),max(r['streak'] for r in ds),
                sum(map(done,base)),sum(r['status']=='rescore' for r in base)]
            line=' '.join(map(str,row))
            lines.append(line)
            if not n: print(line)
    for m in ['single','wreath']:
        pair=[(r,a[m,*k[1:]]) for k,r in a.items() if k[:2]==('kit',pol)]
        complete=[p for p in pair if all(map(done,p))]
        assert len(pair)==250
        print(pol,m,'both done',len(complete),'means kit then variant (turns, Pages)',
              [(avg([p[i] for p in complete],'turns'),avg([p[i] for p in complete],'pages')) for i in (0,1)])
        for val,source in [('turns',complete),('pages',complete),('first',pair),('firstpg',pair)]:
            diff=[q[val]-r[val] for r,q in source]
            print('  ',val,'delta',fmt(diff),'median',st.median(diff),'lower/equal/higher',
                  sum(d<0 for d in diff),sum(d==0 for d in diff),sum(d>0 for d in diff))
        print('examples of limits with repeated passes',
          [(q['seats'],q['seed'],q['chapter'],q['streak']) for r,q in pair if not done(q) and q['streak']>=3][:4])
(T/'by-seat.txt').write_text('\n'.join(lines)+'\n')
print('raw tie cases',[(k,a[k]['status']) for k,r in raw.items() if r['status']=='rescore'])

