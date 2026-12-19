"""Conservative sensitivity analysis with discrete pixels. No lettering rebuilt.
Horizontal dilation acts on numeric row intervals only. All bounds are half-open.
"""
from context import *

@cache
def inputs(k):
    blocks,areas,g=safeguards(k)
    assert json.loads(json.dumps(areas))==study[k]['15']['clearance_rectangles']
    return blocks,{j for j,row,r in areas},g

def perturb(k,delta):
    # At each uncertain word expand the entire ink budget in both coordinates.
    # Regions on both sides of an unresolved contact stay independent.
    blocks,ids,_=inputs(k);out=[]
    for i,(w,rows) in enumerate(blocks):
        if not delta or i not in ids:
            out.append((w,dict(rows)))
            continue
        ext=defaultdict(int)
        for y,line in rows.items():
            wide=0
            for v in range(2*delta+1):wide|=line<<v
            for v in range(y-delta,y+delta+1):ext[v]|=wide
        out.append((w+2*delta,ext))
    return out

@cache
def engine(k,delta,method=perturb):
    blocks=method(k,delta)
    @cache
    def band(i,j,g):
        w=0;pixels=defaultdict(int)
        for p in range(i,j):
            if p>i:w+=g
            length,rows=blocks[p]
            for y,row in rows.items():pixels[y]|=row<<w
            w+=length
        # Base guard 4 columns. At delta>0 guard one extra column for
        # rounding and relative displacement of 2*delta for variable edges.
        d=4+(delta>0)+2*delta
        expanded={y:0 for y in pixels}
        for y,row in pixels.items():
            for a in range(2*d+1):expanded[y]|=row<<a
        return w,-min(pixels),max(pixels)+1,pixels,expanded,d
    @cache
    def pitch(i,j,l,a,b):
        # Every possible adjacent-row contact including half-column shifts.
        w,_,low,_,A,d=band(i,j,a)
        v,up,_,B,_,_=band(j,l,b)
        dx=(w-v)//2+d
        if dx<0:A={y:row<<-dx for y,row in A.items()};dx=0
        B={y:(row|(row<<((w-v)%2)))<<dx for y,row in B.items()}
        for step in range(low+up,0,-1):
            if any(A.get(y+step-1,0)&row for y,row in B.items() if y+step<=low):return step
        raise ValueError('no horizontal overlap')
    return blocks,band,pitch

def ceilgain(x,n):
    return ((100+n)*x+99)//100

def trial(k,n,delta,ends,gaps,uniform=2,method=perturb):
    _,band,pitch=engine(k,delta,method)
    idx=[0]+list(ends);intervals=list(pairwise(idx))
    h=study[k][str(n)]['heading_h']
    met=[band(i,j,g)[:3] for (i,j),g in zip(intervals,gaps)]
    widths=[ceilgain(w,n) for w,u,d in met]
    steps=[pitch(*idx[i:i+3],*gaps[i:i+2]) for i in range(len(gaps)-1)]
    minimum=[ceilgain(x,n)+4 for x in steps]
    advances=[max(v,max(minimum)-uniform) for v in minimum]
    height=ceilgain(h,n)+ceilgain(met[0][1],n)+ceilgain(met[-1][2],n)+sum(advances)+11
    cap=study[k][str(n)]['available']
    return dict(gain=n,stress=delta,ends=list(ends),gaps=list(gaps),widths=widths,steps=advances,
        heights=[list(r[1:]) for r in met],pitch=steps,heading=ceilgain(h,n),available=cap,
        height=height,need=height-115,spare=cap+115-height,side=878-max(widths),
        fits=height<=cap+115 and max(widths)<=878)

def existing():
    data={}
    for k in sorted(prior16):
        data[k]={}
        for n in [15,20]:
            z=study[k][str(n)]
            rows=[trial(k,n,d,z['ends'],z['gaps']) for d in (0,1,2)]
            assert rows[0]['widths']==[math.ceil(w-1e-6) for w in z['widths']]
            assert rows[0]['spare']<=z['spare']
            data[k][str(n)]=rows
    return data

if __name__=='__main__':
    data=existing()
    for n in ('15','20'):
        for d in range(3):
            v=[(k,z[n][d]['spare'],z[n][d]['side']) for k,z in data.items() if not z[n][d]['fits']]
            print(n,d,'failed',len(v),v)
        for k in ('w006','w023'):
            print(k,n,[(z['spare'],z['steps'],z['heights'],z['widths']) for z in data[k][n]])
    save(OUT/'original-stress.json',data)
