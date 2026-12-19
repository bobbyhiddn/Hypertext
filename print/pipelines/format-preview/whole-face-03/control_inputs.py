"""Produce reproducible numeric inputs to the offline review. No card artwork."""
from context import *
from verify_placement import check
from axis import ink
from lineslots import xs

def label_regions(k,im,d):
    if 'center_x' not in d:return {}
    labels=prior30[k]['15']['row']['source_labels']
    cy,t,b,pl,_=xs(k)
    source_boxes=[]
    for i,(v,w) in enumerate(zip(labels,d['label_widths'],strict=True)):
        if v is None:
            assert k=='l027' and i>=5
            source_boxes.append(None)
            continue
        q=ink(im,[v[0]-1,t,v[2]+1,b],140)
        assert w==(115*(q[2]-q[0])+99)//100,(k,i,v,q,w)
        source_boxes.append(q)
    return dict(labels=source_boxes,crowns=d['crown_limits'])

def adjustments():
    rows=read(OUT/'mixed.json')
    checks=read(OUT/'placements.json')['mixed']
    cases={}
    for z,v in zip(rows,checks,strict=True):
        k=z['id']
        assert z['stress']==v['stress'] and k==v['id']
        trial=check(k,z)
        if z['stress']==2:
            assert not trial['room']
            continue
        assert all(t==v['check'][a] for a,t in trial.items()) and trial['room']
        q=v['check'];im=source(k);cap,take,_=reserve_extra(k,im)
        assert json.loads(json.dumps(take(z['need'])))==q['vertical']
        use=defaultdict(int)
        for name,a,b,xs0 in q['vertical']:
            if name=='languages':name+=' left' if xs0[0][0]<497 else ' right'
            use[name]+=b-a
        assert use['languages left']==use['languages right'] and sum(use.values())-use['languages left']==z['need']
        cases[k]=dict(lines=z['text'],gap_before_gain=z['gaps'],widths=z['widths'],
            closest_rows=min(trial['air']),need=z['need'],remaining=z['spare'],available=cap,
            y_bounds=q['y_limits'],heading_top=q['heading_y'],baselines=q['baselines'],
            vertical_spacing_used=dict(use),uncertainty_px=1)
    assert set(cases)=={'w006','w023'}
    return cases

def build():
    outline=read(OUT/'heading-probe.json')
    lots=read(here/'lot-checks.json')
    changed=adjustments()
    out={}
    for k,ed in sorted(edition.items()):
        if ed['role']=='back':continue
        im=source(k)
        info=dict(source_sha256=ed['source_sha256'])
        if ed['role']=='Word':
            info['heading']=outline[k]['boxes']['145']
            if k in changed:info['trial_15']=changed[k]
        else:
            info.update(label_regions(k,im,lots[k]['15']['diagram']))
            info.update(reward_parts=lots[k]['15']['ribbon']['parts'],portion=lots[k]['15']['ribbon']['portion'])
        out[k]=info
    payload=json.dumps(out,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n'
    return payload.encode()
if __name__=='__main__':
    p=OUT/'regions.json'
    q=build()
    if p.exists():assert p.read_bytes()==q
    else:p.write_bytes(q)
    print(len(q),'bytes',len(read(p)),'fronts')
