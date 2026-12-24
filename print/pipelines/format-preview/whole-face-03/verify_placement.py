"""Independent check of each column at half-column resolution. No picture output."""
from edges import *
def check(k,z,method=perturb):
    d=z['stress'];n=z.get('gain',15)
    blocks=method(k,d)
    ends=z['ends']
    assert ends[-1]==len(blocks) and len(ends)==len(z['gaps'])
    starts=[0]+ends[:-1]
    text=[' '.join(prior16[k]['tokens'][i:j]) for i,j in zip(starts,ends)]
    assert ' '.join(text)==content(k) and z.get('text',text)==text
    hh=ceilgain(height(topbox(source(k))),n)
    assert hh==ceilgain(study[k][str(n)]['heading_h'],n)
    bands=[]
    for i,j,g in zip(starts,ends,z['gaps']):
        vec=[g]*(j-i-1) if type(g)==int else g
        assert len(vec)==j-i-1 and all(5<=a<=10 for a in vec)
        lo={};hi={};x=0
        for u,(w,rows) in enumerate(blocks[i:j]):
            if u:x+=vec[u-1]
            for y,bits in rows.items():
                assert 0<=bits.bit_length()<=w
                while bits:
                    bit=bits&-bits
                    a=x+bit.bit_length()-1;bits-=bit
                    lo[a]=min(lo.get(a,100),y)
                    hi[a]=max(hi.get(a,-100),y+1)
            x+=w
        bands.append((x,lo,hi))
    assert z['widths']==[ceilgain(x,n) for x,a,b in bands],(k,n,d,z['widths'],[ceilgain(x,n) for x,a,b in bands])
    air=[];pitches=[]
    for (x,_,a),(y,b,_),step in zip(bands,bands[1:],z['steps']):
        # Compare the x coordinates of every possible close pair. Positive
        # apparent gap on one center rounding cannot cancel a collision on the other.
        limit=2*(4+(d>0)+2*d)+1
        upper={2*u-x:e for u,e in a.items()}
        lower={2*u-y:e for u,e in b.items()}
        p=max(e-lower.get(col+t,999) for col,e in upper.items() for t in range(-limit,limit+1))
        air.append(round(step-p*(100+n)/100,3));pitches.append(p)
    assert min(air)>=4 and pitches==z['pitch'],(k,d,n,air,pitches,z['pitch'])
    up=ceilgain(-min(bands[0][1].values()),n)
    down=ceilgain(max(bands[-1][2].values()),n)
    H=hh+up+down+sum(z['steps'])+11
    cap=study[k][str(n)]['available']
    assert H==z['height'] and cap+115-H==z['spare'],(k,n,d,hh,up,down,H,cap,z)
    return dict(height=H,heading=hh,ascender=up,descender=down,air=air,lines=text,spare=cap+115-H,
                widths=z['widths'],max_width=max(z['widths']),room=H<=cap+115 and max(z['widths'])<=878)
def verify():
    e={}
    for k,row in read(OUT/'original-stress.json').items():
        e[k]={n:[check(k,z) for z in v] for n,v in row.items()}
    results=[]
    for z in read(OUT/'mixed.json'):
        k=z['id'];d=z['stress'];res=check(k,z)
        if res['room']:
            im=source(k)
            cap,take,_=reserve_extra(k,im)
            ops=take(z['need'])
            y=654-sum(b-a for _,a,b,cols in ops if b<=654)
            end=y+115+z['need']
            heading_y=y+3
            starts=[heading_y+res['heading']+5+res['ascender']]
            for step in z['steps']:starts.append(starts[-1]+step)
            assert starts[-1]+res['descender']+3==end
            assert end<=769+cap and y>=630
            res.update(vertical=ops,baselines=starts,y_limits=[y,end],heading_y=heading_y)
        results.append(dict(id=k,stress=d,check=res))
        print(k,d,res['height'],res['spare'],res['air'],res.get('baselines'))
    assert len(e)==16
    save(OUT/'placements.json',dict(original=e,mixed=results,clean_sources_acquired=0))
if __name__=='__main__':verify()
