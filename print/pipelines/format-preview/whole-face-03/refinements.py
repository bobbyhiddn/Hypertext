"""Conservative retry. Compare each unknown contact versus whole-word inflation.
No pixel is attributed at a junction. All full words and strokes stay in sequence.
"""
from wraps import *
import stress

@cache
def localized(k,d):
    # In this scenario only the uncertainty envelopes grow, never unrelated
    # measured clean strokes on the opposite side of an affected word.
    # Source coordinates remain half-open. Make the entire x guard available.
    blocks,res,guard=safeguards(k)
    m=prior16[k]
    from spans_review import planes
    meta=list(planes(k))
    grown=[]
    spans_by_id={j:(i,z) for j,i,z in res}
    for j,(w,orig_rows) in enumerate(blocks):
        if j not in spans_by_id or not d:
            grown.append((w,dict(orig_rows)));continue
        i,regions=spans_by_id[j];row=meta[i]
        _,c,boxes,js,b,clean=row
        n=j-sum(len(z[1]) for z in m['sites'][:i])
        l,r=boxes[n]
        start=(boxes[n-1][1]+l)//2 if n else 65
        stop=(boxes[n+1][0]+r)//2 if n+1<len(boxes) else 970
        L=min([l]+[x for x,y in clean if start<=x<stop]+[a for a,h in regions])
        y1=guard[1] if set(m['tokens'][j])&set('gjpqy;,Q') else 2
        rows=defaultdict(int,{y:z<<d for y,z in orig_rows.items()})
        for x,X in regions:
            assert x>=L and X<=L+w
            for y in range(-guard[0],y1):
                assert (orig_rows.get(y,0)>>(x-L))&((1<<(X-x))-1)==(1<<(X-x))-1
            for y in range(-guard[0]-d,y1+d):
                rows[y]|=((1<<(X-x+2*d))-1)<<(x-L)
        grown.append((w+2*d,dict(rows)))
    return grown

def compare():
    report=[]
    for k in ('w006','w023'):
        for d in (1,2):
            outer=perturb(k,d)
            inner=localized(k,d)
            assert all(w==v and all(bits==bits&big.get(y,0) for y,bits in small.items())
                for (w,small),(v,big) in zip(inner,outer))
    for k in ('w006','w023'):
        for d in (1,2):
            for n in (15,20):
                result=choose(k,n,d,method=localized)
                print(k,d,n,result['choice']['spare'],result['choice']['steps'],result['choice']['text'])
                report.append(result)
    save(OUT/'local-sensitivity.json',report)

def three(k,d,method=perturb):
    # Round expansively at each line, allow five actual pixels between
    # words AFTER gain. Use the entire box, ignoring any possible nesting.
    assert k=='w006'
    q=prior16[k]['tokens']
    blocks=method(k,d)
    lines=[(0,10),(10,21),(21,32)]
    widths=[];bounds=[]
    for i,j in lines:
        r=blocks[i:j]
        widths.append(ceilgain(sum(w for w,z in r),15)+5*(len(r)-1))
        bounds.append([ceilgain(-min(min(z) for w,z in r),15),ceilgain(1+max(max(z) for w,z in r),15)])
    steps=[left[1]+right[0]+4 for left,right in pairwise(bounds)]
    height=ceilgain(study[k]['15']['heading_h'],15)+11+sum(sum(b) for b in bounds)+8
    cap,take,_=reserve_extra(k,source(k))
    lim=878
    room=cap+115-height
    return dict(stress=d,widths=widths,room=room,heading=ceilgain(study[k]['15']['heading_h'],15),
        heights=bounds,steps=steps,minimum_gap_after_scale=5,needs=height-115,
        clear=room>=0 and max(widths)<=lim,limit=lim,lines=[' '.join(q[i:j]) for i,j in lines])

if __name__=='__main__':
    compare()
    for d in range(3):print(three('w006',d))
