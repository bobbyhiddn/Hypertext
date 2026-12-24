"""Pin joins to intact letters in the same role, same raster and same hand."""
from ink import *
# Component rectangles are half open. Tokens start at zero. No ambient fonts.
joins={
 'w003':[
 [[276,696,292,738],[['p',2,[505,696,519,718],278,696],['l',14,[717,716,724,738],276,716]]],
 [[312,696,327,738],[['y',2,[540,696,554,718],312,696],['h',15,[101,716,116,738],312,716]]],
 [[860,696,874,738],[['p',11,[505,696,519,718],860,696],['f',25,[744,689,755,712],859,715]]]],
 'w004':[
 [[903,696,919,737],[['p',16,[401,696,414,716],903,696],['h',34,[603,716,617,737],905,716]]]]
}
def controls(k):
    im=master(k)
    row=edition[k]
    card=(R/row['source']).parents[1]/'card.json'
    require(digest(card)==row['recipe'])
    c=read(card)['content']
    o=read(F/'whole-face-01/unresolved.json')[k]
    require(o['source']==row['source_sha256'],k)
    require(' '.join(o['tokens'])==c['ABILITY_TEXT'],k,'copy')
    return im,c,o

def samples(k):
    im,c,o=controls(k)
    cc=carriers(im,(80,685,956,770))
    header=carriers(im,(410,654,622,685))
    h=phrase(header,[(i,0,0) for i in range(len(header))])
    sites=[(j,center,a,b) for j,(center,cuts) in enumerate(o['sites']) for a,b in cuts]
    require(len(sites)==len(o['tokens']))
    left,donors,evidence=same_role(cc,joins[k])
    labels={};parts=defaultdict(list)
    for i,(bb,core,fringe) in enumerate(cc):
        if i in left:continue
        a,b,r,d=bb
        score=[(sum(1 for x,y in core if l-2<=x<u+2 and abs(y-cen)<12),z)
            for z,(j,cen,l,u) in enumerate(sites)]
        (val,z),(v2,_)=sorted(score,reverse=True)[:2]
        require(val and val>v2 and d-b<=31 and len(core)>3,'ambiguous component',bb,val,v2)
        labels[i]=z
        parts[z].append((i,0,0))
    require(len(labels)+len(left)==len(cc))
    for target,src,dx,dy in donors:
        require(src in labels)
        parts[target].append((src,dx,dy))
    for j in evidence:
        for m in j['matches']:
            idx=next(i for i,(b,q,f) in enumerate(cc) if b==tuple(m['source']))
            m['from']=o['tokens'][labels[idx]]
            m['to']=o['tokens'][m['token']]
            require(m['glyph'] in m['from'] and m['glyph'] in m['to'],m)
    tiles=[]
    for z,(j,center,a,b) in enumerate(sites):
        unit=phrase(cc,parts[z])
        x,y,r,d=unit['b']
        require(abs(x-a)<=3 and abs(r-b)<=3 and y<=center<d,'off-site',z,unit['b'],a,b)
        unit.update(token=o['tokens'][z],base=o['bases'][j],id=z,origin=j)
        tiles.append(unit)
    return im,h,tiles,evidence,cc,header

if __name__=='__main__':
    for name in joins:
        im,h,t,e,cc,hc=samples(name)
        print(name,h['b'],e)
        print('tokens',len(t),'cores',sum(u['size'] for u in t))
        for u in t:
            if u['id'] in {i[1] for c,items in joins[name] for i in items}:
                print(u['token'],u['b'])

