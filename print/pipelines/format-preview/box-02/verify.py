from pages import *
from audit import audit,issues,trimbox
from learn import checkroles,check_ink
def validate(tag,trim,k,g):
 z=read(d/(tag+'.json'));n=img(d/(tag+'-native.png'))
 require(z['card']==k and z['gain']==g and z['layout']==tag[-1] and z['source']==edition[k])
 require(not z['approved'] and z['physical'] is None)
 require(pixels(n)==z['native'] and pixels(trim)==z['trim']==pixels(cropprint(print_fit(n))),tag)
 im,orig,ref,c=load(k)
 require([list(ImageChops.difference(a,b).getbbox()) for a,b in ((im,n),(orig,trim))]==z['changes'])
 require(pixels(orig)==pixels(img(d/(k+'-original.png'))))
 require(audit(k,g,tag[-1],n,trim,z)==z['audit'] and not issues(z['audit']))
 gaps=[]
 def compare(name,observed,prior):require(observed>=prior,tag,name,observed,prior);gaps.append([name,observed,prior])
 def lookup(data,key):return next(f for f in data['fields'] if f['role']==key)
 if c:
  a,clear=check_ink(k,im,n,c,z['fields'])
  require(clear==z['below_trivia'] and len(a)==3 and min(z['gaps'])>=4)
  placed=[q for line in z['tiles'] for q in line]
  require([q['index'] for q in placed]==[None,*range(len(placed)-1)])
  require(' '.join(q['word'] for q in placed[1:])==c['ABILITY_TEXT'])
  require(all(t['scale']==1+g/100 for t in placed))
  for f in z['fields']:
   if not f['role'].startswith(('ot','nt')):require(f['dst']==f['src']==lookup(ref,f['role'])['src'])
  for fn,scale in ((list,'native'),(trimbox,'print')):
   def origbox(key):return fn(lookup(ref,key)['src'])
   def target(key):return fn(lookup(z,key)['dst'])
   for p in ('ot','nt'):
    parts=[f for f in z['fields'] if f['role'].startswith(p) and not f['role'].endswith('heading')]
    require(' '.join(f['text'] for f in parts)==c[p.upper()+'_VERSE_LINE'])
    start=origbox('ot-1' if p=='ot' and k=='w008' else p)
    oldgap=start[1]-origbox(p+'-heading')[3]
    head=target(p+'-heading');addr=target(p+'-reference')
    compare(scale+p+' side',addr[0]-head[2],oldgap)
    compare(scale+p+' text',target(p+'-1')[1]-max(head[3],addr[3]),oldgap)
    rs=[fn(f['dst']) for f in parts[1:]]
    prior={'w003':(861,861),'w004':(857,864),'w008':(862,864)}[k] if p=='ot' else (825,829)
    for a,b in pairwise(rs):
     compare(scale+p+' line',b[1]-a[3],fn([0,prior[1],1,prior[1]])[1]-fn([0,prior[0],1,prior[0]])[1])
   left=[fn(f['dst']) for f in z['fields'] if f['role'].startswith('ot')]
   right=[fn(f['dst']) for f in z['fields'] if f['role'].startswith('nt')]
   compare(scale+' cross',min(r[0] for r in right)-max(r[2] for r in left),origbox('nt-heading')[1]-origbox('ot-2' if k=='w008' else 'ot')[3])
   last=max(r[3] for r in left+right)
   compare(scale+' script',target('left-heading')[1]-last,origbox('left-heading')[1]-origbox('nt')[3])
   for p in ('left','right'):
    for q,u in pairwise([p+'-'+name for name in ('heading','script','translit','refs')]+['notes-heading','trivia']):
     compare(scale+' '+q,target(u)[1]-target(q)[3],origbox(u)[1]-origbox(q)[3])
  # Read final ink at each word or phrase, not just its metadata.
  for tok in placed:
   l,t,r,b=trimbox(tok['placed'])
   require(trim.crop((l,t,r,b)).getchannel('R').getextrema()[0]<120,tag,tok['word'])
 else:
  diag=[f for f in z['fields'] if f['role'].startswith(('slot','plus'))]
  require([f['text'] for f in diag]==['NOUN','+','VERB','+','ADJECTIVE','+','NAME','+','TITLE'])
  require(not z['three_facts'] and z['rules']==edition[k]['rules'])
  for f in z['fields'][:-8]:
   require(f['scale']==(1 if f['text']=='+' else 1+g/100))
   lo,hi=trim.crop(trimbox(f['dst'])).getchannel('R').getextrema()
   require(lo<105 and hi>151,f['role'])
  for f in z['fields'][-8:]:require(f['src']==f['dst'])
  require(' '.join(q['text'] for q in z['fields'][:-17])=='CHAPTER VALUE: 8 POINTS PORTION VALUE: 1/2 LETTERS')
 return dict(tag=tag,trim=z['trim'],gaps=gaps,contrast=z['audit'],facts=len(z['three_facts']))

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
d=base/'trial01';p=base/'print03'
out={'duplicate_matches':[same(d,base/'trial02'),same(p,base/'print04')],'pdf':{},'checks':[]}
require(out['duplicate_matches']==[76,4],out)
sheet=Image.new('RGB',(2376,3672),'white')
for col,g in enumerate([15,20]):
    f=p/f'Hypertext-Boxes-{g}.pdf'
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
            pg=i+1
            words=pages[i].findall('.//{*}word')
            bounds=[[float(w.attrib[q]) for q in ('xMin','yMin','xMax','yMax')] for w in words]
            require(all(l>=19 and a>=16 and r<=773 and b<=594 and (b<126 or a>378) for l,a,r,b in bounds),pg,'type margin')
            txt=norm(run_cmd('pdftotext','-layout','-f',pg,'-l',pg,f,'-').decode())
            for line in [*names,*(award if k=='l002' else sample),*notes[k],edition[k]['label'].title(),f'+{g}%','Actual size (100%)','2 inches / 50.8 mm','Reading in hand']:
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
