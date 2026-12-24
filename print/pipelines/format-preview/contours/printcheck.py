from pathlib import Path
from PIL import Image,ImageStat
import io,subprocess,hashlib,json,csv,re,xml.etree.ElementTree as ET
from collections import Counter
home=Path(__file__).resolve().parent
pdf=home/'Hypertext-Spacing-Study.pdf'
idx=json.loads((home/'plate-index.json').read_text())
def read(*args):return subprocess.check_output(args)
def verify():
 info=read('pdfinfo',pdf).decode()
 assert '612 x 792 pts' in info and re.search(r'Pages:\s+4\b',info)
 f=read('pdffonts',pdf).decode()
 assert 'Noto' not in f and all('yes yes yes' in row for row in f.splitlines() if 'Liberation' in row)
 pages=ET.fromstring(read('pdftotext','-bbox',pdf,'-')).findall('.//{*}page')
 assert len(pages)==4
 seen=Counter()
 for i,p in enumerate(pages,1):
  runs=[(r.text,*[float(r.attrib[a]) for a in ['xMin','yMin','xMax','yMax']]) for r in p.findall('.//{*}word')]
  texts=[v for v in idx['labels'] if v[0]==i]
  assert Counter(''.join(s for s,*a in runs))==Counter(''.join(''.join(q[1].split()) for q in texts)),i
  images=[v for v in idx['images'] if v[0]==i]
  for j,(s,x,y,r,b) in enumerate(runs):
   assert min(x,y,612-r,792-b)>18,(s,x,y,r,b)
   for t,l,a,h,z in runs[:j]:
    assert min(h,r)-max(l,x)<.06 or min(z,b)-max(a,y)<.06,(s,t,x,y,l,a)
   for ix,kind,k,l,t,w,h,*rest in images:
    assert min(r,l+w)-max(x,l)<.06 or min(b,t+h)-max(y,t)<.06,(i,s,k)
  for ix,kind,k,x,y,w,h,m,n,digest in images:
   seen[kind]+=1
   assert abs(w/h-m/n)<1e-7
   if kind=='Christmas':assert (w,h,m,n)==(180,252,750,1050)
   if kind=='folded':assert (w,h)==(171,243)
   if kind in ('spacing','reward'):
    gain=int(k[-2:])
    base=(689/1024+1034/1536)/2 if kind=='spacing' else 1
    assert abs(w/m*300/72/base-1-gain/100)<1e-7
  im=Image.open(io.BytesIO(read('pdftoppm','-f',str(i),'-l',str(i),'-singlefile','-r','288','-png',pdf))).convert('RGB')
  assert im.size==(2448,3168)
  def dot(x,y):return max(im.getpixel((x*4,y*4)))<200
  assert all(dot(x,747) for x in range(24,168))
  assert all(dot(x,y) for x in [24,96,168] for y in [744,750])
  im.resize((1224,1584),Image.Resampling.LANCZOS).save(home/f'page{i}.png')
  if i<=2:im.crop((72,1500,2380,2064)).save(home/f'real{i}.png')
  print(i,len(runs),'tokens audited',len(images),'placements. Ruler 144 pt.')
 assert seen=={'Christmas':13,'folded':2,'detail':5,'spacing':176,'reward':30}
 print('Size',pdf.stat().st_size,'bytes','Digest',hashlib.sha256(pdf.read_bytes()).hexdigest()[:16])
if __name__=='__main__':verify()
