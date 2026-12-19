"""Connectivity is not ownership. Read whole connected ink at independent cutoffs."""
from context import *
def trace(im,box,levels):
    l,t,r,b=box
    crop=im.crop(box)
    field=crop.getchannel('R')
    out=[]
    for level in levels:
        lum=field.point(lambda v:0 if v<level else 255)
        bounds=[(list(bb([(x+l,y+t) for x,y in p])),len(p)) for p in components(lum,1) if len(p)>=5]
        out.append((level,sorted(bounds)))
    return out

def examine():
    refs=read(OUT/'word-controls.json')['controls']
    dots=[r['dot'] for r in refs['in'] if r.get('dot')]
    # Probe fixed sites only. No assignment, even where tonal cores disconnect.
    hover=trace(source('w052'),(221,690,281,741),[65,78,90,103,115,125,135,145,156,166,176,186])
    separate=[];touching=[]
    for level,regions in hover:
        core=[a for a,s in regions if 249<=a[0]<=252 and 714<=a[1]<=717 and a[2]<=255 and a[3]<=720]
        stalk=[a for a,s in regions if 248<=a[0]<=251 and 720<=a[1]<=723 and a[2]<=257 and a[3]>=737]
        fused=[a for a,s in regions if a[0]<=251 and a[1]<698 and a[2]>=266 and a[3]>=719]
        if core:
            assert not fused and len(core)==len(stalk)==1
            assert abs(sum(core[0][::2])-sum(stalk[0][::2]))<=2
            separate.append(level)
        elif fused:touching.append(level)
    assert 145 in separate and 156 in touching
    keys=('width','height','stem_distance','offset','above','left')
    marks={k:rng(d[k] for d in dots) for k in keys}
    check={}
    for k in sorted(prior16):
        im=source(k);d,pts,units=read_lines(k,im)
        regions=list(d['cross'])
        if k=='w052':regions=[[247,691,273,741]]
        if k=='w054':regions=[[794,693,821,742],[70,772,79,780]]
        check[k]=[dict(box=b,probe=trace(im,(b[0]-4,b[1]-3,b[2]+4,b[3]+3),[90,125,145,156,166])) for b in regions]
    assert all(check.values())
    out=dict(controls=len(dots),ranges=marks,hover=hover,independent_cores=separate,
             connected=touching,upper_word_descent=rng(v['below'] for v in refs['top']),
             contacts=check,permission_to_separate=False,proof_of_ownership=False)
    save(OUT/'contacts.json',out)
    print(len(dots),marks,len(check),sum(map(len,check.values())),separate,touching)
if __name__=='__main__':examine()
