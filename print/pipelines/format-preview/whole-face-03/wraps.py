"""Find less fragile full-word breaks. This is measurement, never a print file."""
from stress import *
from concurrent.futures import ProcessPoolExecutor

def legal(tokens,i):
    return (tokens[i-1] not in ('LORE','CONTEXT','COMPLEXITY','or','up') and
            tokens[i]!='or' and tokens[i-2:i]!=['up','to'] and
            not (tokens[i-1].isdigit() and tokens[i]=='or'))

def rank(t,ids,gaps,z,spread):
    # Penalize stranded introductory words and breaks in stock game phrases.
    weak=set(('a an the another any of to on your at from that into those in and has whose '
              'my two three Then If then that one That for each').split())
    cut=sum(t[i-1] in weak or t[i-1].endswith("'s") for i in ids[:-1])
    phrase=sum(t[i-1][-1] in ';.,' for i in ids[:-1])
    widths=z['widths'];w=sum(widths)/len(widths)
    score=round(sum((x-w)**2 for x in widths)/len(widths)+
                1100*sum((p-8)**2 for p in gaps)+32000*cut-9000*phrase+
                1600*max(0,6-z['spare'])+2600*max(0,6-z['side']))
    return (max(0,-z['spare']),max(0,2-z['spare']),max(0,4-z['side']),spread,len(gaps),score)

def choose(k,n,delta,counts=(3,4),spreads=(2,4,6),method=perturb,spacing=(8,7,9,6,10),minwidth=355):
    blocks,band,pitch=engine(k,delta,method)
    t=prior16[k]['tokens'];N=len(t)
    widths=[w for w,r in blocks]
    @cache
    def gaps(i,j):
        w=sum(widths[i:j])
        return [g for g in spacing if minwidth<=ceilgain(w+g*(j-i-1),n)<=874]
    @cache
    def split(i,r):
        if r==1:return [(N,)] if gaps(i,N) else []
        if (sum(widths[i:])+min(spacing)*(N-i-r))*(100+n)>87400*r:return []
        results=[]
        for j in range(i+1,N+2-r):
            if not legal(t,j) or not gaps(i,j):continue
            results.extend((j,)+s for s in split(j,r-1))
        return results
    best={};seen=0
    for count in counts:
        for ids in split(0,count):
            pairs=list(pairwise((0,)+ids))
            for g in product(*(gaps(i,j) for i,j in pairs)):
                if max(g)-min(g)>2:continue
                seen+=1
                z=trial(k,n,delta,ids,g,method=method)
                for spread in spreads:
                    if spread!=2:
                        if z['spare']>=2:break
                        z=trial(k,n,delta,ids,g,spread,method)
                    val=rank(t,ids,g,z,spread)
                    if spread not in best or val<best[spread][0]:
                        best[spread]=(val,dict(z,text=[' '.join(t[i:j]) for i,j in pairs],
                             max_step_change=spread))
    if not best:return dict(id=k,gain=n,stress=delta,options=0)
    chosen=min(best.values(),key=lambda p:p[0])[1]
    assert ' '.join(chosen['text'])==content(k)
    return dict(id=k,gain=n,stress=delta,options=seen,choice=chosen,
                alternatives={str(s):z for s,(v,z) in best.items()})

def run(k):
    start=read(OUT/'original-stress.json')[k]
    values=[]
    for delta in (1,2):
        for n in (15,20):
            z=start[str(n)][delta]
            if k in ('w006','w023','w003','w004') or z['spare']<4 or z['side']<6:
                ans=choose(k,n,delta)
                values.append(ans)
        engine.cache_clear()
    return values

if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=4) as ex:
        rows=sum(list(ex.map(run,sorted(prior16))),[])
    for r in rows:
        v=r.get('choice',{})
        print(r['id'],r['gain'],r['stress'],r['options'],
            v.get('spare'),v.get('gaps'),v.get('steps'),v.get('text') if r['id'] in ('w006','w023') else '',
            [c['spare'] for c in r.get('alternatives',{}).values()])
    save(OUT/'tested-wraps.json',rows)
