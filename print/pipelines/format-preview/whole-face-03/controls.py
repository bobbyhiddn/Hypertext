"""Independent measurements using only undisputed intact words. No images written."""
from context import *

def mark(k,t,i,j,l,r,b,q):
    assert min(x for x,y in q)==l and max(x for x,y in q)+1==r
    center=[x for x,y in q if -14<=y-b<=-5]
    left,right=min(center),max(center)+1
    return dict(id=k,index=i,row=j,word=t,x=[l,r],baseline=b,width=r-l,body=right-left,
                over=[left-l,r-right],above=b-min(y for x,y in q),
                below=max(y for x,y in q)+1-b,ink=len(q))

def dots(row,q):
    # Accept ONLY an already isolated component above its own stem in a clean 'in'.
    b=row['baseline'];l,r=row['x'];s=set(q)
    parts=[]
    while s:
        pending=[s.pop()];pixels=set(pending)
        for a,y in pending:
            near={(a+i,y+j) for i in (-1,0,1) for j in (-1,0,1)} & s
            s-=near;pixels.update(near);pending.extend(near)
        parts.append(list(bb(pixels)))
    possible=[a for a in parts if 2<=width(a)<=8 and 2<=height(a)<=8 and a[3]<=b-12 and a[2]<=l+(r-l)/2]
    if len(possible)!=1:return
    a=possible[0]
    stems=[p for p in parts if p[1]>=a[3] and p[0]<=sum(a[::2])/2<p[2] and height(p)>9 and width(p)<=(r-l)/2]
    if len(stems)!=1:return
    st=stems[0]
    return dict(box=a,stem=st,stem_distance=st[1]-a[3],above=b-a[1],
                offset=(a[0]+a[2]-st[0]-st[2])/2,left=a[0]-l,width=width(a),height=height(a))

def inspect():
    refs=defaultdict(list)
    for k in sorted(set(fixed90)-set(prior16)):
        for args in audit(k):
            ok=mark(k,*args)
            if ok['word']=='in':ok['dot']=dots(ok,args[-1])
            refs[ok['word']].append(ok)
    evidence=[]
    for k in sorted(prior16):
        m=prior16[k];blocks,res,guard=safeguards(k)
        assert json.loads(json.dumps(res))==study[k]['15']['clearance_rectangles']==study[k]['20']['clearance_rectangles']
        for j,i,bands in res:
            t=m['tokens'][j]
            sample=refs[t];assert sample and all(x['id']!=k for x in sample)
            w=m['widths'][j]
            # Conditional comparison only. Record scale mismatch rather than rescale a control.
            nearby=[r for r in sample if abs(r['body']-w)<=max(2,.08*w)]
            evidence.append(dict(id=k,word=t,index=j,row=i,width=w,budget=blocks[j][0],
                         guard=guard,regions=bands,matched_count=len(nearby),count=len(sample),
                         nearest=min(sample,key=lambda a:abs(a['body']-w)),
                         near_above=rng(a['above'] for a in nearby),near_below=rng(a['below'] for a in nearby),
                         near_left=rng(a['over'][0] for a in nearby),near_right=rng(a['over'][1] for a in nearby),
                         sole_source=False,clearance_only=True))
    assert {v['id'] for v in evidence}==set(prior16)
    index={k:refs[k] for k in sorted({v['word'] for v in evidence})}
    return evidence,index

if __name__=='__main__':
    e,c=inspect()
    save(OUT/'word-controls.json',dict(comparisons=e,controls=c))
    print('disputed tokens',len(e),'distinct strings',len(c),'clean examples',sum(map(len,c.values())))
    print('missing similar width',[(q['id'],q['index'],q['word'],q['width'],q['nearest']['body']) for q in e if not q['matched_count']])
    print('guard exceptions',[(q['id'],q['word'],q['guard'],q['near_above'],q['near_below']) for q in e if q['matched_count'] and (q['guard'][0]<q['near_above'][-1] or q['guard'][1]<q['near_below'][-1])])
    print('overhang',rng(a['near_left'][-1] for a in e if a['matched_count']),rng(a['near_right'][-1] for a in e if a['matched_count']))
    show=[r for r in c['in'] if r.get('dot')]
    print(len(show),'clean dots',[(k,rng(u['dot'][k] for u in show)) for k in ('width','height','above','stem_distance','offset','left')])
    print('top',[(k,rng(r[k] for r in c['top'])) for k in ('width','above','below')])
    print('special',[(k,[ (q['word'],q['near_above'],q['near_below'],q['near_left'],q['near_right']) for q in e if q['id']==k]) for k in ('w006','w023','w052')])
