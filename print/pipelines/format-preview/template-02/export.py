"""Build the four proof cases from pinned inputs in a new directory."""
from word import *
from lot import build_lot
from settings import *
import argparse
sys.path.insert(0,str(F/'trivia-01'))
import trivia
keys=('w003','w004','w008','l002')
styles={'A':'Classic','B':'Reading','C':'Inline'}
selected=read(F/'trivia-01/selection.json')
require(trivia.build()==selected and len(selected)==120,'selection changed')
require(sum(1 for a in selected.values() if a.get('legacy_count')==4)==31)
require(sum(1 for a in selected.values() if a['bullets_count']==3)==90)
require(max((z.get('characters',0),k) for k,z in selected.items())==(454,'w008'))

def bullets(im):
    groups=sorted((bounds,len(q)) for bounds,q in components(im,(84,1285,107,1420),120) if len(q)>30)
    return sorted(groups,key=lambda z:z[0][1])

def check_ink(k,master,out,c,fields):
    tr=fields[-1]
    require(tr['role']=='trivia')
    lines=tr['text'].split(' • ')
    trivia.verify(selected[k]['facts'],lines)
    require(3==len(lines)==len(bullets(master))==len(bullets(out)))
    dy=tr['dst'][1]-tr['src'][1]
    require([(tuple(translate(b,0,dy)),n) for b,n in bullets(master)]==bullets(out),'bullet contact')
    rows=[]
    for i,(b,n) in enumerate(bullets(out)):
        # Each fact on these three plates occupies two lines. Check each
        # line *inside* its body. No cuts through overlapping descenders.
        samples=[]
        for t in [b[1]+3,b[1]+26]:
            m=out.crop((109,t-1,963,t+2)).getchannel('R')
            samples.append(sum(m.histogram()[:113]))
        require(min(samples)>=36,'missing wrap',i,samples)
        rows.append(dict(text=lines[i],bullet=b,lines=samples))
    # No stray ink between the last fact and the bottom cap.
    border=1429+dy+(7 if k in ('w004','w008') else 0)
    clear=border-tr['dst'][3]
    require(clear>=4 and out.crop((90,tr['dst'][3],948,border+1)).getchannel('R').getextrema()[0]>=104,'bottom rule',clear)
    return rows,clear

def word_case(k,g,v):
    im,h,ts,rep,cc,hc=stone() if k=='w008' else samples(k)
    recipe=(R/edition[k]['source']).parents[1]/'card.json'
    require(digest(recipe)==edition[k]['recipe']==selected[k]['source_sha256'])
    c=trivia.print_record(read(recipe))['content']
    trivia.verify(selected[k]['facts'],c['TRIVIA_BULLETS'])
    require(all(e['overlap']>=.87 and e['coverage']>=.87 and
                min(m['fraction'] for m in e['matches'])>=.8 for e in rep))
    p=plan_for(k,g,v);panel,ledger=reflow(im,p,cc+hc)
    pos=positions(k,g,v,h,ts,p)
    out,rec,gaps,marks=set_play(panel,pos,g,v,p)
    parts=[t for line in rec for t in line]
    require([s['index'] for s in parts]==[None,*range(len(ts))])
    require(' '.join(s['word'] for s in parts[1:])==c['ABILITY_TEXT'])
    require(all(s['scale']==(100+g)/100 for s in parts))
    fields=panels(k,c,im,out,p,v)
    facts,clear=check_ink(k,im,out,c,fields)
    require(' '.join(z['text'] for z in fields if z['role'] in ('ot','ot-1','ot-2'))==c['OT_VERSE_LINE'])
    require(next(z['text'] for z in fields if z['role']=='nt')==c['NT_VERSE_LINE'])
    if k=='w008':
        old=im.crop((416,864,473,897))
        require(pixels(old)!=pixels(out.crop((416,fields[2]['dst'][1],473,fields[2]['dst'][1]+33))))
    return out,dict(fields=fields,contacts=rep,tiles=rec,lines=marks,clearance=gaps,panel=p['area'],
            divider_rows=ledger,three_facts=facts,below_trivia=clear,
            counts=[c['STAT_'+a] for a in ['LORE','CONTEXT','COMPLEXITY']],
            correction='Omit duplicated they at the OT line break' if k=='w008' else None)

def render(k,g,v,d):
    require(k in keys and g in [15,20] and v in styles)
    im=master(k)
    old=Image.open(R/edition[k]['print']).convert('RGB')
    require(pixels(print_fit(im))==pixels(old))
    if k[0]=='l':
        trivia.verify(selected[k]['facts'],[])
        out,report=build_lot(k,g,v)
        limit=[44,273,988,1411];report['three_facts']=[]
    else:
        out,report=word_case(k,g,v)
        limit=[43,625,993,1458]
    change=ImageChops.difference(out,im).getbbox()
    a,b,r,e=limit
    require(a<=change[0] and b<=change[1] and r>=change[2] and e>=change[3],k,change)
    orig=cropprint(old)
    proof=cropprint(print_fit(out))
    box=ImageChops.difference(orig,proof).getbbox()
    require(box[1]>=int(8+b*1034/1536)-4 and box[3]<=int(8+e*1034/1536)+5,k,box)
    tag=k+'-'+str(g)+v
    report.update(version='hypertext/post-art/panel-02',id=k,gain=g,layout=styles[v],
        source=edition[k],scale=int(100+g),edit_window=limit,change=change,trim_changes=box,
        trim=pixels(proof),native=pixels(out),physical=None,approved=False)
    print(tag,change,'clearance',report.get('below_trivia','diagram'))
    write(d/(tag+'.json'),report)
    proof.save(d/(tag+'.png'),dpi=(300,300))
    out.save(d/(tag+'-native.png'))
    if g==15 and v=='A':orig.save(d/(k+'-original.png'),dpi=(300,300))
def run(d):
    d.mkdir()
    for k in keys:
        for g in (15,20):
            for v in styles:render(k,g,v,d)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('folder',type=Path)
    run(parser.parse_args().folder)
