"""Study of w003. Translations only, including at the slash. Run with python3 -B plate.py output-name."""
from pathlib import Path
import sys,json,hashlib
D=Path(__file__).resolve().parent
P=D.parent/'mighty-parchment-01'
sys.path.insert(0,str(P))
import highlights as h
from PIL import Image,ImageDraw,ImageFilter,ImageChops
c=h.c
check=c.require
src=h.im
bg,prior,old,z,levels,problem=h.make()
check(not problem)
check(Image.open(P/'first/MIGHTY-comparison.png').crop((810,109,1560,1159)).tobytes()==old.tobytes())
area=(517,648,964,1220)
sheet=h.framed()
stock=h.stock()
for top in (775,1086):
    box=536,top-11,947,top+12
    sheet.paste(stock.crop(c.translate(box,-52,-635)),box)
draw=ImageDraw.Draw(sheet)
c.split(draw,546,928,775)
for y1,y2 in [(950,1024),(1093,1214)]:
    draw.line((733,y1,733,y2),fill='#ab7842')
    draw.line((734,y1,734,y2),fill='#f4d699')
# The centre rule stops clear of the two large words.
base=prior.copy()
base.paste(sheet.crop(area),area)
records=[]
ink=Image.new('RGBA',src.size)
guard=Image.new('L',src.size)
def set_run(f,tag,cx,top,pts=None,words=None):
    l,t,r,b=f['window']
    tile=src.crop((l,t,r,b))
    red=tile.getchannel('R')
    if pts is None:
        m=red.point(lambda v:255 if v<f['cutoff'] else 0)
    else:
        m=Image.new('L',tile.size)
        for x,y in pts:m.putpixel((x-l,y-t),255)
    a,y0,u,v=c.translate(m.getbbox(),l,t)
    if pts is None:check(list(f['src'])==[a,y0,u,v],tag)
    dx=cx-(a+u)//2
    dy=top-y0
    dst=c.translate((a,y0,u,v),dx,dy)
    x,y,rr,bb=dst
    check(x>=519 and rr<=961 and y>=650 and bb<=1218,tag,dst)
    support=ImageChops.multiply(m.filter(ImageFilter.MaxFilter(3)),red.point(lambda k:255 if k<(205 if f['cutoff']==145 else 207) else 0))
    dstbox=c.translate((l,t,r,b),dx,dy)
    check(not ImageChops.multiply(guard.crop(dstbox),support).getbbox(),tag)
    guard.paste(255,dstbox,support)
    ink.paste(tile,dstbox,support)
    records.append((dict(role=tag,original=f['role'],text=words or f['text'],src=[a,y0,u,v],dst=dst,count=m.histogram()[255]),m,f['window'],dstbox))
for f in z['fields']:
    tag=f['role']
    if tag[:3] in ('ot-','nt-'):
        a,b,x,y=f['dst']
        set_run(f,tag,(a+x)//2,b+(8 if tag[:3]=='ot-' else -159))
def wrap(tag,cut,lines):
    f=c.orig[tag]
    groups=[set() for _ in lines]
    for (l,t,r,b),ps in c.components(src,f['window'],126):
        i=sum(l>=s for s in cut)
        groups[i].update(ps)
    check(sum(map(len,groups))==f['count'],tag)
    check(('' if 'heading' in tag else ' ').join(t[0] for t in lines)==f['text'])
    for i,(pts,(words,x,y)) in enumerate(zip(groups,lines)):
        set_run(f,tag+str(i),x,y,pts,words)
wrap('left-heading',[287],[('HEBREW/',619,955),('ARAMAIC',619,994)])
set_run(c.orig['right-heading'],'right-heading',847,975)
for side,x,cut,strings in [('left',619,[268,374],['OT Refs: Gen 6:4','• Gen 10:8','• Gen 10:9']),
    ('right',847,[726,839],['NT Refs: Luke 1:49','• Rom 4:21','• Acts 18:24'])]:
    for suffix,y in [('script',1028),('translit',1096)]:
        tag=side+'-'+suffix
        set_run(c.orig[tag],tag,x,y)
    wrap(side+'-refs',cut,[(s,x,y) for s,y in zip(strings,[1142,1170,1197])])
fields=[a[0] for a in records]
c.fit_roles(fields)
pieces=[]
for f in fields:
    l,t,r,b=f['dst']
    win=(l-10,t-10,r+10,b+10)
    m=guard.crop(win).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2.9))
    pieces.append((f['role'],f['dst'],f['src'],win,m))
# The slash overhangs the next glyph's bounding box. Count each component once.
paired=[]
for i in (0,1):
    _,m,win,_=records[9+i]
    paired.append(m)
check(not ImageChops.multiply(*paired).getbbox())
whole=src.crop(win).getchannel('R').point(lambda v:255 if v<126 else 0)
check(ImageChops.lighter(*paired).tobytes()==whole.tobytes())
controls=[]
for i in (0,1):
    # Test each fragment against a trim of the source with only the OTHER line blanked.
    fragment=src.copy()
    fragment.paste((244,220,169),win,paired[1-i].filter(ImageFilter.MaxFilter(3)))
    controls.append(c.cropprint(c.print_fit(fragment)))
def test(i,f):
    rec=c.measure(src,c.old,out,trim,f)
    if i in (9,10):
        part=c.measure(src,controls[i-9],out,trim,f)
        rec['missed']=part['missed']
    return rec
lev={f['role']:0 for f in fields}
for n in range(14):
    paper=h.light(base,pieces,lev)
    out=base.copy()
    out.paste(paper.crop(area),area)
    out.paste(ink,(0,0),ink.getchannel('A'))
    trim=c.cropprint(c.print_fit(out))
    measures=[test(i,f) for i,f in enumerate(fields)]
    problems=c.issues(measures)
    if not problems:break
    for tag,(a,b),(u,v),loss in problems:
        lev[tag]=min(100,lev[tag]+max(4,round(2.2*max(a-b,u-v))))
print('remaining',problems,'tries',n+1,'delta',ImageChops.difference(old,trim).getbbox())
print([(f['role'],f['dst']) for f in fields])
check(not problems,problems)
for f,m,window,box in records:
    dif=ImageChops.difference(src.crop(window),out.crop(box))
    check(not any(ImageChops.multiply(a,m).getbbox() for a in dif.split()),f['role'])
for a,b in ((prior,out),(old,trim)):
    l,t,r,d=ImageChops.difference(a,b).getbbox()
    if a==prior:check(l>=517 and t>=648 and r<=964 and d<=1220)
    else:check(l>=375 and t>=440 and r<=684 and d<=834)
check(guard.getbbox() and trim.size==(750,1050))
dest=D/sys.argv[1]
dest.mkdir()
picture=Image.new('RGB',(1590,1189),'#122337')
pen=ImageDraw.Draw(picture)
for x,title,face in [(30,'Previous',old),(810,'Paired languages',trim)]:
    pen.rectangle((x-2,107,x+751,1160),fill='#B58D56')
    c.title_line(pen,x+375,title,'')
    picture.paste(face,(x,109))
for name,a in [('MIGHTY',trim),('MIGHTY-study',picture)]:
    p=dest/(name+'.png')
    a.save(p,dpi=(300,300))
    check(Image.open(p).tobytes()==a.tobytes())
manifest=dict(source=c.digest(P/'first/MIGHTY-comparison.png'),script=c.digest(D/'plate.py'),requirement='REQ-PPAUG-054',fields=fields,levels=lev,checks=measures,outputs={q.name:c.digest(q) for q in sorted(dest.glob('*.png'))},physical=None)
(dest/'measurements.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
print('all passed',manifest['outputs'])

