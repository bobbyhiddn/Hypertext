"""Duplex hand-test decks, one file per comparison. Print sides alternate."""
from catalogue import *
from reportlab import rl_config
rl_config.useA85=0
rl_config.invariant=1
from reportlab.pdfgen import canvas
import gc
def slot5(index):
 return 36+180*(index%4),306-252*(index//4)
def partner(i):
 return 4*(i//4)+3-i%4
def page5(c,case,n,reverse,labels):
 navy='#182A45';gold='#875123';pine='#14584E'
 code=case[0]
 hue=dict(D=navy,E=pine,F=gold)[code]
 def caption(x,y,s,size,face='S',color=navy,align='l',bound=705):
  w=fm.stringWidth(s,face,size)
  x=x if align=='l' else x-w
  require(30<=x and x+w<=762 and w<=bound and (y<=40 or y>=573))
  c.setFillColor(HexColor(color));c.setFont(face,size);c.drawString(x,y,s)
 def edge(x,y,X,Y,w=.45,clr=navy):
  c.setLineWidth(w);c.setStrokeColor(HexColor(clr));c.line(x,y,X,Y)
 side='BACKS' if reverse else 'FACES'
 chapter=dict(D='Title band',E='Stacked',F='Columns')[code]
 caption(36,578,'H Y P E R T E X T    /    BABEL ALPHA',10,'S',hue,bound=216)
 caption(251,577,f'{code}   {chapter}    +{case[1:]}%',14,'B',hue,bound=190)
 caption(756,578,f'READING PROOF   03     /     {n:02d}  of  15     /     {side}',10,'S',hue,'r',284)
 caption(36,26,'US Letter landscape    /    100%    /    Duplex on short edge    /    Cut on front ticks',9.5,bound=430)
 caption(578,26,'2 inches',9.5,'S',navy,'r',65)
 edge(612,30,756,30,1.15,hue)
 for x in [612,684,756]:edge(x,25,x,35,1.15,hue)
 for x in [36,216,396,576,756]:
  for y,s in [(54,-1),(558,1)]:edge(x,y+s*2,x,y+s*9)
 for y in [54,306,558]:
  edge(26,y,34,y);edge(758,y,766,y)
def build5(job):
 case,folder=job
 index=read(MATCH/'cards.json');require(digest(MATCH/'cards.json').startswith('d96c332d621730b9'))
 recs=index['cases'][case];require([q['id'] for q in recs]==keys5)
 path=folder/f'Hypertext-{case}.pdf'
 require(not path.exists())
 c=Canvas(str(path),pagesize=(792,612),invariant=1,pageCompression=0,initialFontName='S')
 c.setTitle('Hypertext    /    Babel Alpha    /    Reading proof '+case)
 c.setAuthor('Hypertext')
 c.setSubject('Full-size comparisons with original backs. For tabletop testing.')
 pages=[]
 for n in range(15):
  batch=recs[8*n:8*n+8]
  for reverse in (False,True):
   items=[]
   c.bookmarkPage(f'page{len(pages)+1}')
   if not reverse:
    c.addOutlineEntry(f'{n+1:02}    {batch[0]["label"].title()}    /    {batch[-1]["label"].title()}',f'page{len(pages)+1}')
   page5(c,case,n+1,reverse,batch)
   for i in range(8):
    r=batch[partner(i) if reverse else i]
    front=r['id'];face=front[0]+'000' if reverse else front
    if reverse:
     ref=index['backs'][face]
     file=MATCH/ref['file'];check=ref['sha']
    else:
     ref=r;file=F/r['source']/(r['stem']+'.png');check=r['front']
    require(digest(file)==check)
    image=Image.open(file).convert('RGB')
    require(image.size==(750,1050) and pixels(image)==ref['trim'])
    x,y=slot5(i)
    c.drawImage(ImageReader(image),x,y,180,252,mask=None)
    items.append(dict(card=front,image=face,sha=ref['trim'],left=x,bottom=y))
   pages.append(items)
   c.showPage()
 c.save();del c;gc.collect()
 receipt=dict(file=path.name,case=case,sha=digest(path),bytes=path.stat().st_size,pages=pages)
 write(folder/(case+'.json'),receipt)
 print(case,receipt['bytes'],receipt['sha'][:16],flush=True)
 return receipt['sha']
if __name__=='__main__':
 for name in sys.argv[1:]:
  require(name.startswith('print') and name[5:].isdigit())
  d=MATCH/name;d.mkdir(exist_ok=True)
  for case in cases:
   path=d/f'Hypertext-{case}.pdf'
   if path.exists():
    require(digest(path)==read(d/(case+'.json'))['sha'])
    continue
   build5((case,d))
  print(name,'complete',flush=True)
