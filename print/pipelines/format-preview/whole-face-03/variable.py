"""Explore interword space only, including mixed gaps on the same line.
A sum of absolute pitch constraints is used, never a synthetic picture.
"""
from edges import *
from random import Random
from functools import lru_cache
from itertools import combinations
def tune(k,d,rounds,method=perturb):
    t=prior16[k]['tokens'];N=len(t)
    blocks=method(k,d);head=ceilgain(study[k]['15']['heading_h'],15)
    cap=study[k]['15']['available']
    rng=Random(int(k[1:])*101+d)
    @lru_cache(maxsize=16000)
    def band(i,j,g):
        x=0;bits=defaultdict(int)
        for p in range(i,j):
            if p>i:x+=g[p-i-1]
            w,rows=blocks[p]
            for y,row in rows.items():bits[y]|=row<<x
            x+=w
        return x,-min(bits),max(bits)+1,dict(bits)
    @lru_cache(maxsize=64000)
    def pitch(i,j,l,a,b):
        w,_,low,A=band(i,j,a)
        v,up,_,B=band(j,l,b)
        pad=5+2*d
        diff=(w-v)//2
        B={y:(row|row<<((w-v)%2))<<max(0,diff+pad) for y,row in B.items()}
        dx=max(0,-pad-diff)
        for dist in range(low+up,0,-1):
            for y,row in B.items():
                r=A.get(y+dist-1,0)
                if r:
                    spread=r
                    for _ in range(2*pad):spread|=spread<<1
                    if (spread<<dx)&row:return dist
        raise ValueError('disjoint lines')
    choices=[]
    for ends in combinations(range(3,N-3),3):
        if not all(legal(t,i) for i in ends):continue
        idx=(0,)+ends+(N,)
        if all(350<=ceilgain(sum(x for x,_ in blocks[i:j])+8*(j-i-1),15) and
               ceilgain(sum(x for x,_ in blocks[i:j])+6*(j-i-1),15)<=874
               for i,j in pairwise(idx)): choices.append(idx)
    # Favor keeping important phrases and short clauses together.
    bad=set('your those the of from to another a then That that and one in two If'.split())
    def weak(o):
        return sum(t[i-1] in bad or t[i-1].endswith("'s") or
                   (t[i-1]=='card' and t[i]=='type') for i in o[1:-1])
    choices=sorted(choices,key=weak)
    # Check the sign of the offset against the separately implemented
    # constant-gap analysis before attempting any variable spacings.
    for t0 in choices[::8]:
        z=trial(k,15,d,t0[1:],[7,8,9,8],4,method)
        G=[(g,)*(j-i-1) for (i,j),g in zip(pairwise(t0),[7,8,9,8])]
        assert [pitch(*t0[u:u+3],*G[u:u+2]) for u in range(3)]==z['pitch']
    best=None;seen=0
    for count in range(rounds):
        idx=choices[count%len(choices)]
        if count%3==1:idx=rng.choice(choices[:max(1,len(choices)//3)])
        if count%3==2:idx=(0,6,11,22,33) if k=='w023' else (0,7,18,26,32)
        seq=list(pairwise(idx))
        gaps=[]
        for i,j in seq:
            hi=min(10, (763-sum(w for w,b in blocks[i:j]))//(j-i-1))
            avg=rng.randint(6,max(6,hi))
            gaps.append(tuple(min(10,max(6,avg+(rng.choice((-1,0,0,1))))) for u in range(j-i-1)))
        vals=[band(i,j,g) for (i,j),g in zip(seq,gaps)]
        widths=[ceilgain(w,15) for w,*_ in vals]
        if max(widths)>874 or min(widths)<350:continue
        seen+=1
        p=[pitch(*idx[i:i+3],*gaps[i:i+2]) for i in range(3)]
        m=[ceilgain(x,15)+4 for x in p]
        steps=[max(max(m)-4,v) for v in m]
        H=11+head+sum(steps)+ceilgain(vals[0][1],15)+ceilgain(vals[-1][2],15)
        rem=115+cap-H
        score=(max(0,-rem),max(0,2-rem),weak(idx),sum((w-sum(widths)/4)**2 for w in widths)+
             sum((v-8)**2*450 for g in gaps for v in g),-rem)
        if not best or score<best[0]:
            best=score,dict(id=k,stress=d,mode=method.__name__,ends=idx[1:],gaps=gaps,widths=widths,
              height=H,need=H-115,steps=steps,pitch=p,spare=rem,air=4,text=[' '.join(t[i:j]) for i,j in seq])
    return dict(best[1],trials=seen)
if __name__=='__main__':
    rows=[]
    for k in ('w006','w023'):
        for d in (1,2):
            z=tune(k,d,54000);print(z,flush=True);rows.append(z)
    save(OUT/'mixed.json',rows)
