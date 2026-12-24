from sheets import *
from difficult import verify
from audit import issues
base=home
def validate(tag,pic,k,g):
 d=home/('lots01' if k in lots else 'words01')
 im,pr=original(k)
 z=read(d/(tag+'.json'));native=img(d/(tag+'-native.png'))
 require(z['card']==k and z['layout']==tag[-1] and z['gain']==g and z['source']==edition[k] and not z['approved'] and z['physical'] is None)
 require(pixels(native)==z['native'] and pixels(pic)==z['trim']==pixels(cropprint(print_fit(native))))
 ensure_area(im,native,z['areas']);ensure_trim(pr,pic,z['areas'])
 if k.startswith('w'):
  checkroles(im,native,z['fields'])
  c=wordcopy(k)
  require(z['fields'][1]['text']==c['OT_VERSE_LINE'])
  require(min(z['gaps'])>=4 and all(q>=r for _,_,q,r in z['measured_labels']))
  placed=[a for row in z['records'] for a in row]
  require([x['index'] for x in placed]==[None,*range(len(placed)-1)] and all(x['scale']==1+g/100 for x in placed))
  require(' '.join(x['word'] for x in placed[1:])==c['ABILITY_TEXT'])
  require(not issues(z['audit']))
  trivia.verify(selected[k]['facts'],[m['text'] for m in z['fixed'] if m['role'].startswith('fact-')])
  require(pixels(pr.crop((0,705,750,1050)))==pixels(pic.crop((0,705,750,1050))))
  for el in placed:
   require(pic.crop(trimbox(el['placed'])).getchannel('R').getextrema()[0]<120)
 else:require(verify(k,g,tag[-1],im,native,pic,z['rewards'],z['diagram'],z['areas'])==z['minimum'])
 return dict(id=tag,trim=z['trim'])
import re,tempfile,xml.etree.ElementTree as ET
def run_cmd(*args):
    return subprocess.check_output(list(map(str,args)))
def same(a,b):
    x={str(f.relative_to(a)):digest(f) for f in a.rglob('*') if f.is_file()}
    y={str(f.relative_to(b)):digest(f) for f in b.rglob('*') if f.is_file()}
    require(x==y and x,a,b)
    return len(x)
def norm(s):return ''.join(s.split()).replace('’',"'").replace('“','"').replace('”','"')
def img(p):return Image.open(p).convert('RGB')
p=home/'pages01'
out={'duplicate_matches':[same(home/(f+'01'),home/(f+'02')) for f in ('lots','words','pages')],'pdf':{},'checks':[]}
require(out['duplicate_matches']==[570,38,4],out['duplicate_matches'])
sheet=Image.new('RGB',(2376,3672),'white')
for col,g in enumerate([15,20]):
    f=p/f'Hypertext-Fit-{g}.pdf'
    info=run_cmd('pdfinfo',f).decode()
    require(re.search(r'Pages:\s+4\b',info) and '792 x 612 pts' in info and 'Page rot:        0' in info,info)
    rows=[line.split() for line in run_cmd('pdfimages','-list',f).decode().splitlines()[2:]]
    require(len(rows)==16)
    idx=read(p/f'index-{g}.json');require(len(idx)==16)
    bb=ET.fromstring(run_cmd('pdftotext','-bbox',f,'-'))
    pages=bb.findall('.//{*}page')
    require(len(pages)==4)
    stats=[]
    with tempfile.TemporaryDirectory(dir=base/'work') as td:
        t=Path(td)
        run_cmd('pdfimages','-png',f,t/'embedded')
        for i,k in enumerate(cards):
            d=home/('lots01' if k in lots else 'words01')
            pg=i+1
            words=pages[i].findall('.//{*}word')
            bounds=[[float(w.attrib[q]) for q in ('xMin','yMin','xMax','yMax')] for w in words]
            require(all(l>=19 and a>=16 and r<=773 and b<=594 and (b<126 or a>378) for l,a,r,b in bounds),pg,'type margin')
            txt=norm(run_cmd('pdftotext','-layout','-f',pg,'-l',pg,f,'-').decode())
            for line in [*names,*(award if k.startswith('l') else sample),*notes[k],edition[k]['label'].title(),f'+{g}%','Actual size (100%)','2 inches / 50.8 mm','Reading in hand']:
                require(norm(line) in txt,pg,line,txt)
            for j,kind in enumerate(('original','D','E','F')):
                ix=i*4+j; r=rows[ix]; x=24+188*j
                require(int(r[0])==pg and r[3:6]==['750','1050','rgb'] and r[12:14]==['300','300'],r)
                tag=k+'-'+(kind if j==0 else str(g)+kind)
                a=img(t/f'embedded-{ix:03d}.png')
                require(a.size==(750,1050) and pixels(a)==pixels(img(d/(tag+'.png'))),tag,'pixel mismatch')
                require(idx[ix]==dict(page=pg,stem=tag,sha=pixels(a),trim=[x,126,180,252]))
                if j:out['checks'].append(validate(tag,a,k,g))
                else:require(pixels(a)==pixels(cropprint(img(R/edition[k]['print']))))
            run_cmd('pdftoppm','-f',pg,'-l',pg,'-singlefile','-r',300,f,t/'page')
            page=img(t/'page.ppm')
            require(page.size==(3300,2550))
            ticks=[]
            for x in (25,97,169):
                centre=round(x*300/72)
                ink=[m for m in range(centre-8,centre+9) if page.getpixel((m,2279))[0]<100]
                require(4<=len(ink)<=7 and max(ink)-min(ink)==len(ink)-1,ink)
                ticks.append((min(ink)+max(ink)+1)/2)
            require([ticks[1]-ticks[0],ticks[2]-ticks[1]]==[300,300],ticks)
            require(all(page.getpixel((x,2291))[0]<100 for x in range(105,704)),'ruler')
            for x in (24,212,400,588):
                left=round(x*300/72)
                require(left>=100 and left+750<=3200)
                for y in [525,1574]:
                    require(page.getpixel((left+60,y))!=page.getpixel((50,y)),(x,y,'trim'))
            sheet.paste(page.resize((1188,918),Image.Resampling.LANCZOS),(1188*col,918*i))
            stats.append(dict(card=k,words=len(words),ruler=ticks))
            print(g,k,ticks,'OK',flush=True)
    out['pdf'][f.name]=dict(sha256=digest(f),bytes=f.stat().st_size,pages=stats)
require(len(out['checks'])==24)
sheet.save(base/'checks/pages.jpg',quality=94)
write(base/'verification.json',out)
print('PASS',len(out['checks']),'variants, 8 pages, 32 exact image streams, 8 rulers',[(f.name,digest(f)[:16]) for f in sorted(p.glob('*.pdf'))])
