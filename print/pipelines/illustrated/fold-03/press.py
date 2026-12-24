"""Independent print checks. Run after make.py. Covers, trim, folios and all type."""
from pathlib import Path
from subprocess import check_output
from collections import Counter
import json,io,re,xml.etree.ElementTree as ET,hashlib
from PIL import Image,ImageChops
import edition
D=edition.output()
P=D/edition.TITLE
plan=json.loads((D/'panels.json').read_text())
assert len(plan)==32
info=check_output(['pdfinfo',P],text=True)
assert re.search(r'Pages:\s+4\b',info) and '792 x 612 pts' in info
assert 'Reading proof 03' in info and 'D15 E15 F15 D20 E20 F20' in info
for page in check_output(['pdftotext','-layout',P,'-'],text=True).split('\f')[:4]:
 assert 'READING PROOF 03' in ' '.join(page.split())
fonts=check_output(['pdffonts',P],text=True)
assert 'Noto' not in fonts
for name in ['LiberationSerif','LiberationSans']:
 assert all('yes yes yes' in line for line in fonts.splitlines() if name in line) and name in fonts,fonts
def getboxes():
 doc=ET.fromstring(check_output(['pdftotext','-bbox',P,'-']))
 return [[(word.text,*[float(word.attrib[n]) for n in ['xMin','yMin','xMax','yMax']]) for word in pg.findall('.//{*}word')] for pg in doc.findall('.//{*}page')]
def close(p,q):return abs(p-q)<.23
def checktext():
 pages=getboxes();assert len(pages)==4
 gaps=[]; words=0
 for side,page in enumerate(pages):
  assigned=0
  for key,p in plan.items():
   if p['side']!=side+1: continue
   assert f"{('I' if side<2 else 'II')}-{(side%2)*8+p['position']:02}"==key
   ox,oy=54+171*((p['position']-1)%4),63+243*((p['position']-1)//4)
   group=[(s,x-ox,y-oy,X-ox,Y-oy) for s,x,y,X,Y in page if ox<=x<ox+171 and oy<=y<oy+243]
   words+=len(group);assigned+=len(group)
   margins=[min(x,y,171-X,243-Y) for s,x,y,X,Y in group]
   assert min(margins)>=8,(key,min(margins),[item for item,m in zip(group,margins) if m<8])
   gaps.append(min(margins))
   norm=lambda z:''.join(z.split())
   assert Counter(''.join(s for s,*_ in group))==Counter(''.join(norm(t['text']) for t in p['text'])),(key,group)
   for t in p['text']:
    if t['face']=='R':assert t['size']>=11
    # Match the exact PDF run by position. Read order within the physical panel.
    found=sorted([(x,s) for s,x,y,X,Y in group if t['x']-.3<=x and X<=t['x']+t['width']+.4 and y<t['y']<Y],key=lambda v:v[0])
    assert norm(t['text'])==''.join(s for x,s in found),(key,t,found)
   for i,(s,x,y,X,Y) in enumerate(group):
    for a,l,t,r,b in group[:i]:
     assert min(X,r)-max(x,l)<.05 or min(Y,b)-max(y,t)<.05,(key,s,a)
    for im in p['images']:
     l,t,w,h=im['box']
     assert min(X,l+w)-max(x,l)<.05 or min(Y,t+h)-max(y,t)<.05,(key,s,im)
  assert assigned==sum(Y>63 and y<549 for s,x,y,X,Y in page)
 print('Text and styles OK',words,'tokens. Minimum clearance',min(gaps),'pt')
 return min(gaps)
def press():
 records=[]
 for n in range(4):
  im=Image.open(io.BytesIO(check_output(['pdftoppm','-singlefile','-f',str(n+1),'-l',str(n+1),'-png','-r','288',P]))).convert('RGB')
  assert im.size==(3168,2448)
  def dark(x,y):return max(im.getpixel((int(x*4),int(y*4))))<210
  assert all(dark(x,577) for x in range(594,738))
  assert all(dark(x,y) for x in (594,666,738) for y in (574,580))
  assert all(dark(x,y) for x in (225,396,567) for y in (62,550))
  assert all(dark(x,306) for x in (54,738))
  assert all(dark(x+a*k,y+b*h) for x,k in ((54,-1),(738,1)) for y,h in ((63,-1),(549,1)) for a,b in ((7,0),(0,7)))
  body=im.crop((54*4,63*4,738*4,549*4))
  for x in (171,342,513):
   assert body.crop(((x-3)*4,16,(x+3)*4,482*4)).convert('L').getextrema()==(255,255)
  assert body.crop((20,240*4,679*4,246*4)).convert('L').getextrema()==(255,255)
  body.resize((1368,972),Image.Resampling.LANCZOS).save(D/f'side{n+1}.png')
  im.resize((1188,918),Image.Resampling.LANCZOS).save(D/f'paper{n+1}.jpg',quality=88)
  records.append(hashlib.sha256(im.tobytes()).hexdigest())
 return records
def fold():
 # Columns viewed from front. Short-edge duplex reverses columns, preserves rows.
 # Fold the bottom under the top. Reverse side is enclosed between front layers.
 assert (738-54,549-63)==(684,486)
 assert (792-738,612-549)==(54,63)
 assert (684/4,486/2)==(171,243)
 pairings=[];packets=[]
 for sheet in (0,2):
  for i in range(8):
   x=54+171*(i%4); y=63+243*(i//4)
   j=(i//4)*4+3-i%4
   assert (792-x-171,y)==(54+j%4*171,63+j//4*243)
   pairings.append([sheet//2+1,i+1,j+9])
  # Start flat, collapse from right to left. Top is at the start of the stack.
  strip=[[(i+1,1),(i+5,-1)] for i in range(4)]
  for mountain in (True,False,True):
   pleat=[(v,-z) for v,z in reversed(strip.pop())]
   strip[-1]=strip[-1]+pleat if mountain else pleat+strip[-1]
  stack=strip[0]
  assert stack[0]==(1,1) and stack[-1]==(4,-1)
  assert sorted(x for x,_ in stack)==list(range(1,9))
  packets.append(stack)
 return dict(short_edge=pairings,top_to_bottom=packets,faces_out=[1,4],layers=16,trim_pt=[684,486],folded_pt=[171,243],card_pt=[180,252],loaded_box=None)
if __name__=='__main__':
 metrics=fold()
 metrics['min_text_clearance_pt']=checktext()
 metrics['rasters_288dpi']=press()
 (D/'press.json').write_text(json.dumps(metrics,indent=2))
 print('4 sides, 32 panels, fold order and press marks verified. Real weight, alignment and bulge unknown.')

