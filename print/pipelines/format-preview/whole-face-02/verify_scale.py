from pathlib import Path
from PIL import Image
import hashlib,io,subprocess,json,xml.etree.ElementTree as ET
from collections import Counter
base=Path(__file__).resolve().parent
pdf=base/'Hypertext-Reading-Scale.pdf'
def read(*cmd):return subprocess.check_output(cmd)
idx=json.loads((base/'study-index.json').read_text())
manifest=json.loads((base.with_name('whole-face-01')/'review/operator_review/ppaug-046-offline/edition.json').read_text())['cards']
def sha(b):return hashlib.sha256(b).hexdigest()
def check():
 pages=ET.fromstring(read('pdftotext','-bbox',pdf,'-')).findall('.//{*}page')
 assert len(pages)==2
 f=read('pdffonts',pdf).decode()
 assert 'Noto' not in f and all('yes yes yes' in row for row in f.splitlines() if 'Liberation' in row)
 sheet=Image.new('RGB',(1660,1056),'#BBBBBB')
 assert len(idx['images'])==17
 imgs=read('pdfimages','-list',pdf).decode().splitlines()[2:]
 assert len(imgs)==17
 assert Counter(a[-1] for a in idx['images'])=={1:5,1.15:6,1.2:6}
 assert Counter(a[1] for a in idx['images'])=={'w003':3,'w004':3,'l027':5,'w006':3,'w023':3}
 assert len({(a[1],a[-1],str(a[2])) for a in idx['images']})==17
 # pdfimages writes the embedded images in page order. Compare every decoded pixel.
 read('pdfimages','-png',pdf,str(base/'tmp/embedded'))
 for i,(im,row) in enumerate(zip(idx['images'],imgs)):
  page,k,rect,x,y,w,h,m,n,dg,scale=im
  assert int(row.split()[0])==page and row.split()[12:14]==[str(round(300/scale))]*2,row
  assert abs(w-m*.24*scale)<.001 and abs(h-n*.24*scale)<.001
  if not rect:assert (m,n,w,h,scale)==(750,1050,180,252,1)
  src=base.with_name('whole-face-01')/'review'/manifest[k]['print']
  assert sha(src.read_bytes())==manifest[k]['print_sha256']
  a=Image.open(src).convert('RGB')
  assert a.size==(825,1125)
  a=a.crop((37,37,787,1087))
  if rect:a=a.crop(rect)
  b=Image.open(base/f'tmp/embedded-{i:03d}.png').convert('RGB')
  assert a.size==b.size==(m,n) and sha(a.tobytes())==sha(b.tobytes())==dg
 for i,page in enumerate(pages,1):
  assert (float(page.get('width')),float(page.get('height')))==(612,792)
  words=[(r.text,*[float(r.get(a)) for a in ['xMin','yMin','xMax','yMax']]) for r in page.findall('.//{*}word')]
  assert Counter(''.join(s for s,*a in words))==Counter(''.join(''.join(s.split()) for n,s in idx['labels'] if n==i))
  for j,(s,x,y,r,b) in enumerate(words):
   assert min(x,y,612-r,792-b)>23
   for t,l,a,h,z in words[:j]:
    assert min(h,r)-max(l,x)<.06 or min(z,b)-max(a,y)<.06,(s,t,x,y,l,a)
   for ix,k,rect,l,t,w,h,*rest in idx['images']:
    if ix==i:assert min(r,l+w)-max(x,l)<.06 or min(b,t+h)-max(y,t)<.06,(i,s,k)
  picture=Image.open(io.BytesIO(read('pdftoppm','-f',str(i),'-l',str(i),'-singlefile','-r','288','-png',pdf))).convert('RGB')
  assert picture.size==(2448,3168)
  assert all(max(picture.getpixel((4*x,4*744)))<150 for x in range(40,184))
  assert all(max(picture.getpixel((4*x,4*y)))<150 for x in (40,112,184) for y in (740,748))
  sheet.paste(picture.resize((816,1056),Image.Resampling.LANCZOS),((i-1)*844,0))
  print(i,len(words),'words, ruler 144 pt, borders and type clean')
 sheet.save(base/'paper.png')
 print(pdf.name,pdf.stat().st_size,sha(pdf.read_bytes()),'verified 17 rasters')
if __name__=='__main__':check()
