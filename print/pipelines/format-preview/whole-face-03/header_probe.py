"""Check bounding boxes using multiple thresholds on a taller, wider window."""
from context import *
def probe(k,im,t):
    a=650 if k=='w076' else 652
    field=im.crop((370,a,669,694)).convert('L')
    parts=[]
    for pts in components(field,t):
        x,y,r,b=bb(pts)
        if y+a<=669<b+a and b-y>=15:
            parts.append((x+370,y+a,r+370,b+a,len(pts)))
    return [min(q[0] for q in parts),min(q[1] for q in parts),max(q[2] for q in parts),max(q[3] for q in parts)],parts
def run():
    report={}
    for k in sorted(study):
        im=source(k)
        h=study[k]['15']['heading_h']
        if h!=study[k]['20']['heading_h']:print('old difference',k,h,study[k]['20']['heading_h'])
        data={str(t):probe(k,im,t)[0] for t in (110,125,135,141,145,150,156)}
        report[k]=dict(heights={t:height(v) for t,v in data.items()},prior=h,boxes=data,control=topbox(im))
    for t in report['w003']['heights']:
        delta=Counter(v['prior']-v['heights'][t] for v in report.values())
        print(t,delta,'min',min(v['heights'][t] for v in report.values()),'max',max(v['heights'][t] for v in report.values()))
    for k,v in report.items():
        if any(abs(v['heights'][t]-v['heights']['135'])>1 for t in ('125','141','145')) or v['heights']['145']>v['prior'] or k in ('w003','w004','w006','w023','w013','w059','w057','w076'):
            print(k,v['prior'],v['heights'],v['boxes']['135'])
    save(OUT/'heading-probe.json',report)
if __name__=='__main__':run()
