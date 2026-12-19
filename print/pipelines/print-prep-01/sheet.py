"""Single paper proof only. Use verified trims directly. No change to card artwork."""
from preflight import *
import re,tempfile,subprocess
from reportlab import rl_config
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
rl_config.useA85=0
rl_config.invariant=1
rows={r['id']:r for r in csv.DictReader((P/'source-check.csv').open())}
front=['w003','w004','w015','l002','l019','w065','l027','l029']
backs=[front[(i//4)*4+3-i%4][0]+'000' for i in range(8)]
check(backs==['l000','w000','w000','w000','l000','l000','w000','l000'])
def original(k):
 r=rows[k]
 p=H/r['proof']
 check(digest(p)==r['proof_sha256'])
 im=rgb(p);check(im.size==trim)
 return im
sheet=P/'Hypertext-Table-Proof.pdf'
navy=HexColor('#182D46');gold=HexColor('#895423');teal=HexColor('#116055')
def build(path):
 c=Canvas(str(path),pagesize=(792,612),invariant=1,pageCompression=0,pdfVersion=(1,7))
 c.setTitle('Hypertext | Table proof');c.setAuthor('Hypertext')
 c.setViewerPreference('PrintScaling','None')
 c.setViewerPreference('Duplex','DuplexFlipShortEdge')
 def label(x,y,s,f,size,color,w):
  check(stringWidth(s,f,size)<=w,s)
  c.setFillColor(color);c.setFont(f,size);c.drawString(x,y,s)
 for side,cards in enumerate((front,backs)):
  label(36,579,'H Y P E R T E X T', 'Helvetica-Bold',11,teal,115)
  label(155,577,'Table proof     /     '+('Backs' if side else 'Faces'),'Times-Bold',16,navy,170)
  note=('Hold up to light to check alignment. Cut from the front.' if side else 'Four Words with paired languages and four sample Lots')
  label(451,579,note,'Helvetica',11,navy,305)
  label(36,27,'US Letter landscape     /     Actual size (100%)     /     Flip on short edge     /     Cut to 2½ × 3½ inches','Helvetica',10,navy,484)
  label(550,27,'2 inches','Helvetica-Bold',10,teal,58)
  c.setLineWidth(1);c.setStrokeColor(teal);c.line(612,30,756,30)
  for x in (612,684,756):c.line(x,25,x,35)
  c.setStrokeColor(gold);c.setLineWidth(.5)
  for x in range(36,757,180):
   c.line(x,44,x,52);c.line(x,560,x,568)
  for y in [54,306,558]:
   c.line(26,y,34,y);c.line(758,y,766,y)
  for j,k in enumerate(cards):
   c.drawImage(ImageReader(original(k)),36+180*(j%4),306-252*(j//4),180,252)
  c.showPage()
 c.save()
def test():
 b=sheet.read_bytes()
 check(b'/PrintScaling /None' in b and b'/Duplex /DuplexFlipShortEdge' in b)
 check(b.count(b'612 30 m 756 30 l')==2)
 check(re.findall(r'180 0 0 252 (\d+) (\d+) cm',b.decode('latin1'))==[(str(x),str(y)) for y in [306,54]*2 for x in [36,216,396,576]])
 def run(*args):return subprocess.check_output([str(a) for a in args]).decode()
 t=run('pdfinfo',sheet)
 check(re.search(r'Pages:\s+2\b',t) and '792 x 612 pts' in t)
 images=run('pdfimages','-list',sheet).splitlines()[2:]
 check(len(images)==16 and all(r.split()[12:14]==['300','300'] for r in images))
 with tempfile.TemporaryDirectory(dir=P) as d:
  d=Path(d)
  build(d/'repeat.pdf');check(digest(d/'repeat.pdf')==digest(sheet))
  run('pdfimages',sheet,d/'tile')
  for p,k in zip(sorted(d.glob('tile-*.ppm')),front+backs,strict=True):
   check(data(rgb(p))==data(original(k)),k)
 print('Both builds equal. 16 trims at 300 ppi. Two 144 pt rulers. Reversed back order confirmed.',sheet.stat().st_size,digest(sheet)[:14])
if __name__=='__main__':
 build(sheet)
 test()

