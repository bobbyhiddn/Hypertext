"""Read the actual print streams independently, at their placed dimensions."""
from press import *
import re
def tool(*a):return subprocess.check_output([str(v) for v in a])
def guide(source):
 g=G/'first';p=g/GUIDE
 ok(sha(p)==read(G/'together.json')['guide']==sha(G/'second'/GUIDE))
 links=list(csv.DictReader((g/'abilities.csv').open()))
 ok(len(links)==19)
 for row in links:
  k='w%03d'%int(row['Number']);z=read(source/'checks'/(k+'.json'))
  card=z['card']
  ok((card['WORD'],card['CARD_TYPE'],card['RARITY_TEXT'],card['ABILITY_TEXT'])==(row['Name'],row['Type'],row['Rarity'],row['Printed ability']),k)
  ok([int(row[s]) for s in ('Lore','Context','Complexity')]==[card['STAT_'+s] for s in ('LORE','CONTEXT','COMPLEXITY')],k)
  ok(' '.join(t['word'] for ln in z['ability'][1:] for t in ln)==row['Printed ability'])
 cuts=read(g/'cuts.json');ok(len(cuts)==11)
 with tempfile.TemporaryDirectory(dir=D) as tmp:
  tool('pdfimages',p,Path(tmp)/'ref')
  for q,path in zip(cuts,sorted(Path(tmp).glob('ref-*.ppm')),strict=True):
   panel=rgb(source/'native'/(q['card']+'.png')).crop(q['crop'])
   ok(identical(panel,rgb(path)) and c.pixels(panel)==q['guide'],q['panel'])
 review=list(csv.DictReader((g/'review.csv').open(encoding='utf-8-sig')))
 ok([r['Finding'] for r in review]==[f'F{n:02}' for n in range(1,30)])
 press=read(g/'press.json')
 ok(press['card_pt']==[180,252] and press['folded_pt']==[171,243] and press['layers']==16)
 return dict(guide=sha(p),abilities=[r['Name'] for r in links],cutouts=[q['guide'] for q in cuts],review=len(review),box=None)
def pagecheck(path,ix,raw,index,record):
 info=tool('pdfinfo',path).decode()
 ok(re.search(r'Pages:\s+30\b',info) and '792 x 612 pts' in info and re.search(r'Page rot:\s+0',info))
 ok(b'/PrintScaling /None' in raw and b'/Duplex /DuplexFlipShortEdge' in raw)
 ok(raw.count(b'612 30 m 756 30 l')==30)
 for x in [612,684,756]:ok(raw.count(f'{x} 25 m {x} 35 l'.encode())==30)
 for x in range(36,757,180):
  for y in [44,560]:ok(raw.count(f'{x} {y} m {x} {y+8} l'.encode())==30)
 for y in [54,306,558]:
  for x in [26,758]:ok(raw.count(f'{x} {y} m {x+8} {y} l'.encode())==30)
 pos=re.findall(rb'180 0 0 252 (\d+) (\d+) cm',raw)
 dims=[q.split() for q in tool('pdfimages','-list',path).decode().splitlines()[2:]]
 text=tool('pdftotext','-layout',path,'-').decode().split('\f')
 ok(len(pos)==len(dims)==240 and len(text)==31)
 counts=Counter();mixed=[]
 with tempfile.TemporaryDirectory(dir=D) as tmp:
  d=Path(tmp);tool('pdfimages',path,d/'card')
  for n,(a,p,r) in enumerate(zip(pos,sorted(d.glob('card-*.ppm')),dims,strict=True)):
   page,slot=divmod(n,8);sheet,back=divmod(page,2)
   row,col=divmod(slot,4)
   x,y=map(int,a)
   ok((x,y)==(36+180*col,306-252*row))
   ok(int(r[0])==page+1 and int(r[1])==n and r[3:6]==['750','1050','rgb'] and r[12:14]==['300','300'])
   original=(W+L)[8*sheet+row*4+(3-col if back else col)]
   key=original[0]+'000' if back else original
   block=rgb(p)
   ok(c.pixels(block)==index[key]['pixels']==c.pixels(rgb(ix/'trim'/(key+'.png'))),n,key)
   ok(record['pages'][page][slot]==dict(card=original,tile=key,x=x,y=y,pixels=c.pixels(block)))
   counts[key]+=1
   if sheet==11 and back:mixed.append(key)
   if slot==0:
    s=''.join(text[page].split())
    ok(all(w in s for w in [f'{sheet+1:02}of15','BACKS' if back else 'FACES','100%','2inches','Christmasproof/03']),page)
    # Rasterize just the ruler band at printing resolution. PDF y increases upward.
    tool('pdftoppm','-r',300,'-f',page+1,'-l',page+1,'-singlefile','-x',2530,'-y',2390,'-W',640,'-H',70,path,d/'marks')
    mask=rgb(d/'marks.ppm').getchannel('R')
    ok(mask.size==(640,70))
    for loc in (20,320,620):
     ok(mask.crop((loc-2,18,loc+3,24)).getextrema()[0]<70,page,loc)
    ok(all(mask.crop((x,31,x+1,39)).getextrema()[0]<70 for x in range(21,620)),page)
 ok(mixed==['l000','l000','w000','w000']+['l000']*4)
 ok(counts==Counter(W+L+['w000']*90+['l000']*30))
 return dict(sheet12back=mixed,placement_count=len(pos),rulers=30,ruler_px=600,ppi=300,counts=counts)
def verify(ix,folder):
 path=folder/PROOF
 index=read(ix/'index.json');record=read(folder/'sheets.json')
 ok(sha(path)==record['pdf'] and sha(ix/'index.json')==record['index'])
 checks=guide(ix)
 print('Guide',len(checks['cutouts']),len(checks['abilities']),checks['review'],flush=True)
 deck=pagecheck(path,ix,path.read_bytes(),index,record)
 print('Print',deck['placement_count'],deck['rulers'],deck['sheet12back'])
 return dict(guide=checks,deck=deck,pdf=sha(path),physical=None)
if __name__=='__main__':
 a,b=sys.argv[1:]
 for label in ('run','press'):
  subprocess.run(['diff','-qr',D/(label+a),D/(label+b)],check=True)
 write(D/('verified'+a+'.json'),verify(D/('run'+a),D/('press'+a)))
