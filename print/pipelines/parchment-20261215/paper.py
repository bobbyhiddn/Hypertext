"""Use intact printer rasters at 300 ppi. Clip bleed in PDF page coordinates."""
from pack import *
from reportlab.pdfgen.canvas import Canvas
from reportlab import rl_config
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
from folded import tool
rl_config.useA85=0
rl_config.invariant=1
SIZE=PRINT/'Check-one-sheet.pdf'
FULL=HOME/'Hypertext-Parchment-Home.pdf'
samples=['w003','w004','w020','w090','w015','w021','l001','l027']
def cards(n,back,one):
 row=samples if one else (W+L)[n*8:n*8+8]
 return [k[0]+'000'for k in row[3::-1]+row[7:3:-1]] if back else row
def create(f):
 one=f==SIZE
 assert not f.exists()
 doc=Canvas(str(f),pagesize=(792,612),invariant=1,pageCompression=0,pdfVersion=(1,7))
 doc.setTitle('Hypertext  /  Parchment  /  '+('Actual size check'if one else'Home deck'))
 doc.setAuthor('Hypertext')
 doc.setSubject('Original Lots and parchment Words. Print at 100 percent on landscape US Letter.')
 doc.setViewerPreference('PrintScaling','None')
 if not one:doc.setViewerPreference('Duplex','DuplexFlipShortEdge')
 navy='#162D44';gold='#91612C';teal='#165D53'
 def tag(x,y,text,font,size,color,space,right=False):
  w=stringWidth(text,font,size)
  assert w<=space,(text,w)
  doc.setFont(font,size);doc.setFillColor(HexColor(color));doc.drawString(x-w if right else x,y,text)
 def rule(x,y,a,b,color,width):
  doc.setLineWidth(width);doc.setStrokeColor(HexColor(color));doc.line(x,y,a,b)
 for page in range(1 if one else 30):
  n,back=divmod(page,2);ids=cards(n,back,one)
  names=[src[k]['label'].title()for k in cards(n,False,one)]
  if not back and not one:
   mark='sheet'+str(n+1);doc.bookmarkPage(mark)
   doc.addOutlineEntry(f'{n+1:02}    {names[0]}  /  {names[-1]}',mark)
  tag(36,578,'H Y P E R T E X T','Helvetica-Bold',11,teal,116)
  tag(155,577,'Parchment','Times-Bold',16,navy,104)
  tag(270,578,'Check the smallest references and the Lot edges in table light.' if one else names[0]+'   /   '+names[-1],'Helvetica',10,navy,315)
  label='SIZE CHECK' if one else f'{n+1:02} of 15     /     '+('BACKS' if back else 'FACES')
  tag(756,578,label,'Helvetica-Bold',11,teal,155,True)
  tag(36,27,'US Letter landscape   /   100%   /   '+('No fitting   /   Measure two inches between the outside ticks'if one else 'Duplex on short edge   /   Cut on front ticks'),'Helvetica',10,navy,480)
  tag(549,27,'2 inches','Helvetica-Bold',10,teal,58)
  rule(612,30,756,30,teal,1)
  for x in [612,684,756]:rule(x,25,x,35,teal,1)
  for x in range(36,757,180):
   for y in (44,560):rule(x,y,x,y+8,gold,.5)
  for y in (54,306,558):
   for x in (26,758):rule(x,y,x+8,y,gold,.5)
  for i,k in enumerate(ids):
   x=36+180*(i%4);y=306-252*(i//4)
   doc.saveState()
   frame=doc.beginPath();frame.rect(x,y,180,252);doc.clipPath(frame,stroke=0,fill=0)
   doc.drawImage(str(KIT/path(k)),x-37*.24,y-38*.24,198,270)
   doc.restoreState()
  doc.showPage()
 doc.save()
def verify(f):
 one=f==SIZE;N=1 if one else 30; raw=f.read_bytes()
 assert b'/PrintScaling /None'in raw and (one or b'/Duplex /DuplexFlipShortEdge'in raw)
 info=tool('pdfinfo',f).decode();assert '792 x 612 pts'in info and int(re.search(r'Pages:\s+(\d+)',info)[1])==N
 assert raw.count(b'612 30 m 756 30 l')==N
 for x in [612,684,756]:assert raw.count(f'{x} 25 m {x} 35 l'.encode())==N
 for x in range(36,757,180):
  for y in [44,560]:assert raw.count(f'{x} {y} m {x} {y+8} l'.encode())==N
 for y in [54,306,558]:
  for x in [26,758]:assert raw.count(f'{x} {y} m {x+8} {y} l'.encode())==N
 positions=re.findall(br'198 0 0 270 ([.0-9]+) ([.0-9]+) cm',raw)
 clips=re.findall(br'(\d+) (\d+) 180 252 re W\*? n',raw)
 dims=[t.split()for t in tool('pdfimages','-list',f).decode().splitlines()[2:]]
 labels=tool('pdftotext','-layout',f,'-').decode().split('\f')
 assert len(positions)==len(clips)==len(dims)==N*8,(len(positions),len(clips),len(dims))
 index=read(HOME/'index.json')
 log=[]
 with tempfile.TemporaryDirectory(dir=D)as d:
  d=Path(d);tool('pdfimages',f,d/'item')
  for n,(p,r)in enumerate(zip(sorted(d.glob('item-*.ppm')),dims,strict=True)):
   page,slot=divmod(n,8);y0,col=divmod(slot,4);sheet,back=divmod(page,2)
   x=36+180*col;y=306-252*y0
   assert list(map(int,clips[n]))==[x,y]
   assert [round(float(u)*100)for u in positions[n]]==[100*x-888,100*y-912]
   k=samples[slot] if one else (W+L)[8*sheet+4*y0+(3-col if back else col)]
   face=(k[0]+'000')if back else k
   assert r[3:6]==['825','1125','rgb']and r[12:14]==['300','300']and int(r[0])==page+1
   assert sha(rgb(p).tobytes())==index[face]['pixels']==sha(rgb(KIT/path(face)).tobytes())
   log.append(face)
   if slot==0:
    s=''.join(tool('pdftotext','-f',page+1,'-l',page+1,'-layout',f,'-').decode().split())
    assert all(u in s for u in ['Parchment','100%','2inches','SIZECHECK'if one else ('BACKS' if back else 'FACES')]),(s,page,one)
    tool('pdftoppm','-r',300,'-f',page+1,'-l',page+1,'-singlefile','-x',2530,'-y',2390,'-W',640,'-H',70,f,d/'ruler')
    mask=rgb(d/'ruler.ppm').getchannel('R')
    for t in [20,320,620]:assert mask.crop((t-2,18,t+3,24)).getextrema()[0]<70
    assert all(mask.crop((j,31,j+1,39)).getextrema()[0]<70 for j in range(21,620))
 assert collections.Counter(log)==collections.Counter(samples if one else W+L+['w000']*90+['l000']*30)
 if not one:assert log[184:192]==['l000','l000','w000','w000']+['l000']*4
 print(f.name,f.stat().st_size,'bytes',N,'rulers',len(log),'images')
 return dict(file=f.name,pdf=file_sha(f),placement_count=len(log),rulers=N,ruler_px=600,ppi=300,images=log,paper=None)
if __name__=='__main__':
 if not SIZE.exists():create(SIZE)
 qc=dict(size=verify(SIZE),guide=read(HOME/'guide.json'))
 if not FULL.exists():create(FULL)
 qc['deck']=verify(FULL);dump(HOME/'verified.json',qc)
