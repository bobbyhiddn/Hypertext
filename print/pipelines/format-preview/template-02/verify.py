"""Verify both builds, the embedded image streams, print geometry and all pilot records."""
from export import *
from proof import heads,word,lot,notes
import subprocess,re,xml.etree.ElementTree as ET,tempfile
def run_cmd(*args):
    return subprocess.check_output(list(map(str,args)))
def same(a,b):
    x={str(f.relative_to(a)):digest(f) for f in a.rglob('*') if f.is_file()}
    y={str(f.relative_to(b)):digest(f) for f in b.rglob('*') if f.is_file()}
    require(x==y and x,a,b)
    return len(x)
def norm(s):return ''.join(s.split()).replace('’',"'").replace('“','"').replace('”','"')
def img(p):return Image.open(p).convert('RGB')
def checkrecord(tag,trim,k,g):
    z=read(d/(tag+'.json')); n=img(d/(tag+'-native.png'))
    require(z['id']==k and z['gain']==g and z['source']==edition[k] and z['layout']==styles[tag[-1]])
    require(z['approved']==False and z['physical'] is None)
    require(pixels(n)==z['native'] and pixels(trim)==z['trim']==pixels(cropprint(print_fit(n))),tag)
    orig=master(k)
    box=ImageChops.difference(n,orig).getbbox()
    a,b,r,e=z['edit_window']
    require(list(box)==z['change'] and a<=box[0]<box[2]<=r and b<=box[1]<box[3]<=e,tag,box)
    require(pixels(cropprint(print_fit(orig)))==pixels(img(d/(k+'-original.png'))))
    if k.startswith('w'):
        checkroles(orig,n,z['fields']);fit_roles(z['fields'])
        require(z['below_trivia']>=4 and min(z['clearance'])>=4,tag)
        c=trivia.print_record(read((R/edition[k]['source']).parents[1]/'card.json'))['content']
        rows,clear=check_ink(k,orig,n,c,z['fields'])
        require(clear==z['below_trivia'] and len(rows)==3)
        tokens=[s for line in z['tiles'] for s in line]
        require(' '.join(s['word'] for s in tokens[1:])==c['ABILITY_TEXT'])
        require([s['index'] for s in tokens]==[None,*range(len(tokens)-1)])
        require(all(s['scale']==(100+g)/100 for s in tokens))
    else:
        require(not z['three_facts'] and not selected[k]['facts'])
        require(len([r for r in z['fields'] if r['role'].startswith('slot-')])==5)
        scaled=[r for r in z['fields'] if r['role'].startswith(('slot-','chapter-','portion'))]
        require(len(scaled)==10 and all(r['scale']==(100+g)/100 for r in scaled))
        plus=[r for r in z['fields'] if r['role'].startswith('plus-')]
        require(len(plus)==4 and all(r['scale']==1 and r['text']=='+' for r in plus))
        require([r['text'] for r in scaled if r['role'].startswith('slot-')]==z['rules']['composition'])
        require([r['role'] for r in z['fields'][5:14]]==['slot-1','plus-1','slot-2','plus-2','slot-3','plus-3','slot-4','plus-4','slot-5'])
        require(pixels(orig.crop((102,752,931,824)))==pixels(n.crop((102,752,931,824))))
    return dict(tag=tag,pixels=z['trim'],changes=box,roles=len(z['fields']),facts=len(z['three_facts']))
d=root/'draft01';p=root/'paper01'
out={'duplicate_matches':[same(d,root/'draft02'),same(p,root/'paper02')],'pdf':{},'checks':[]}
require(out['duplicate_matches']==[76,4],out)
sheet=Image.new('RGB',(2376,3672),'white')
for col,g in enumerate([15,20]):
    f=p/f'Hypertext-Panels-{g}.pdf'
    info=run_cmd('pdfinfo',f).decode()
    require(re.search(r'Pages:\s+4\b',info) and '792 x 612 pts' in info and 'Page rot:        0' in info,info)
    rows=[line.split() for line in run_cmd('pdfimages','-list',f).decode().splitlines()[2:]]
    require(len(rows)==16)
    idx=read(p/f'index-{g}.json');require(len(idx)==16)
    bb=ET.fromstring(run_cmd('pdftotext','-bbox',f,'-'))
    pages=bb.findall('.//{*}page')
    require(len(pages)==4)
    stats=[]
    with tempfile.TemporaryDirectory(dir=root/'work') as td:
        t=Path(td)
        run_cmd('pdfimages','-png',f,t/'embedded')
        for i,k in enumerate(['l002','w008','w004','w003']):
            pg=i+1
            words=pages[i].findall('.//{*}word')
            bounds=[[float(w.attrib[q]) for q in ('xMin','yMin','xMax','yMax')] for w in words]
            require(all(l>=19 and a>=16 and r<=773 and b<=594 and (b<120 or a>372) for l,a,r,b in bounds),pg,'type margin')
            txt=norm(run_cmd('pdftotext','-layout','-f',pg,'-l',pg,f,'-').decode())
            for line in [*heads,*(lot if k=='l002' else word),*notes[k],edition[k]['label'].title(),f'+{g}%','Actual size (100%)','2 inches / 50.8 mm','Layout proof only.']:
                require(norm(line) in txt,pg,line,txt)
            for j,kind in enumerate(('original','A','B','C')):
                ix=i*4+j; r=rows[ix]; x=24+188*j
                require(int(r[0])==pg and r[3:6]==['750','1050','rgb'] and r[12:14]==['300','300'],r)
                tag=k+'-'+(kind if j==0 else str(g)+kind)
                a=img(t/f'embedded-{ix:03d}.png')
                require(a.size==(750,1050) and pixels(a)==pixels(img(d/(tag+'.png'))),tag,'pixel mismatch')
                require(idx[ix]==dict(page=pg,stem=tag,sha=pixels(a),trim=[x,120,180,252]))
                if j:out['checks'].append(checkrecord(tag,a,k,g))
                else:require(pixels(a)==pixels(cropprint(img(R/edition[k]['print']))))
            run_cmd('pdftoppm','-f',pg,'-l',pg,'-singlefile','-r',300,f,t/'page')
            page=img(t/'page.ppm')
            require(page.size==(3300,2550))
            ticks=[]
            for x in (25,97,169):
                centre=round(x*300/72)
                ink=[m for m in range(centre-8,centre+9) if page.getpixel((m,2265))[0]<100]
                require(4<=len(ink)<=7 and max(ink)-min(ink)==len(ink)-1,ink)
                ticks.append((min(ink)+max(ink)+1)/2)
            require([ticks[1]-ticks[0],ticks[2]-ticks[1]]==[300,300],ticks)
            require(all(page.getpixel((x,2279))[0]<100 for x in range(105,704)),'ruler')
            for x in (24,212,400,588):
                left=round(x*300/72)
                require(left>=100 and left+750<=3200)
                for y in [500,1549]:
                    require(page.getpixel((left+60,y))!=page.getpixel((50,y)),(x,y,'trim'))
            sheet.paste(page.resize((1188,918),Image.Resampling.LANCZOS),(1188*col,918*i))
            stats.append(dict(card=k,words=len(words),ruler=ticks))
            print(g,k,ticks,'OK',flush=True)
    out['pdf'][f.name]=dict(sha256=digest(f),bytes=f.stat().st_size,pages=stats)
require(len(out['checks'])==24)
sheet.save(root/'inspect/pages.jpg',quality=94)
write(root/'verification.json',out)
print('PASS',len(out['checks']),'variants, 8 pages, 32 exact image streams, 8 rulers',[(f.name,digest(f)[:16]) for f in sorted(p.glob('*.pdf'))])
