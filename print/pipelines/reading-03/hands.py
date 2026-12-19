"""Create a seven-card private reading hand and one face-up Lot per rotation."""
from pathlib import Path
import json,sys,hashlib,os,subprocess
from PIL import Image
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fonts
from reportlab.pdfbase.ttfonts import TTFont
from reportlab import rl_config
rl_config.useA85=0
rl_config.invariant=1
D=Path(__file__).resolve().parent
H=D.parent
F=H/'format-preview'
M=F/'matched-01'
N=H/'illustrated/fold-03'
K=H/'christmas-2026'
C=Path('/home/cap/Code/Hypertext/.worktrees/christmas-2026')
G=Path('/home/cap/Code/Hypertext-Game/assets/fonts')
def load(p):return json.loads(p.read_text())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(2**20),b''):h.update(block)
 return h.hexdigest()
def rgb(im):return hashlib.sha256(im.tobytes()).hexdigest()
def need(b,*msg):
 if not b:raise ValueError(msg)
def save(p,x):
 raw=json.dumps(x,ensure_ascii=False,indent=1,sort_keys=True)+'\n'
 if p.exists():need(p.read_text()==raw,p)
 else:p.write_text(raw)
def sealed():
 for home,stamp in ((N,'b9bc3fa764fe7c12'),(M,'3b08ab947c873d38')):
  need(sha(home/'SHA256SUMS').startswith(stamp))
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=home,check=True)
 need(sha(N/'first/Hypertext-Folding-Guide-03.pdf')==load(N/'together.json')['guide'])
catalog=load(M/'cards.json')
case={c:{r['id']:r for r in rs} for c,rs in catalog['cases'].items()}
old={('l' if t['deck']=='lots' else 'w')+f"{t['id']:03d}":t for t in load(K/'checks/deck.json')}
codes=('E20','F15','D20','C','E15','F20','D15')
picks=('w003','w004','w008','w011','w013','w020','w052','l027')
rotations='ABCDEFG'
def label(k):return old[k]['label']
def source(k,c):
 if c=='C':
  r=old[k]
  return C/r['print'],r['print_sha256']
 if c=='back':
  r=catalog['backs'][k[0]+'000']
  return M/r['file'],r['sha']
 r=case[c][k]
 return F/r['source']/(r['stem']+'.png'),r['front']
def picture(k,c):
 f,d=source(k,c)
 need(f.resolve().is_relative_to(Path('/home/cap')) and sha(f)==d,k,c)
 with Image.open(f) as p:im=p.convert('RGB')
 if c=='C':
  need(im.size==(825,1125))
  im=im.crop((37,37,787,1087))
 else:
  expect=catalog['backs'][k[0]+'000'] if c=='back' else case[c][k]
  need(rgb(im)==expect['trim'],k,c)
 need(im.size==(750,1050))
 return im
def rotation(i):
 # Keep one of each treatment in each hand. Move the conditions across the Words.
 # The public Lot rotates separately. Present Word cards in a different order, too.
 r=[(k,codes[(j+i)%7]) for j,k in enumerate(picks[:7])]
 return r[3*i%7:]+r[:3*i%7]+[(picks[7],codes[(6+2*i)%7])]
def caption(c,back,trial):
 ink=HexColor('#182A45')
 trim=HexColor('#865722')
 def text(x,y,face,size,t,limit,color=ink,right=False):
  w=fonts.stringWidth(t,face,size)
  need(w<=limit,t,w,limit)
  c.setFillColor(color);c.setFont(face,size);c.drawString(x-w if right else x,y,t)
 def line(x,y,X,Y,w=.45):
  c.setStrokeColor(ink);c.setLineWidth(w);c.line(x,y,X,Y)
 text(36,578,'serif',16,'Hypertext',87)
 text(130,579,'sans',10,'READING PROOF 03    /    HAND '+trial+'    /    '+('BACKS' if back else 'FACES'),302,trim)
 text(756,579,'sans',9.5,'Private reading trial only    /    Keep separate from the game',301,ink,True)
 text(36,32,'sans',9.5,'Letter landscape    /    100%    /    Flip on short edge    /    Cut on front ticks',514)
 text(36,18,'sans',9.5,'Hold seven Words privately. Lay the Lot face up. Record any missed word or mark by card name.',514)
 text(590,26,'sans',9.5,'2 inches',58,ink,True)
 line(612,30,756,30,1.1)
 for x in (612,684,756):line(x,25,x,35,1.1)
 for x in (36,216,396,576,756):
  for y,s in ((54,-1),(558,1)):line(x,y+s*2,x,y+s*9)
 for y in (54,306,558):
  line(26,y,34,y);line(758,y,766,y)
def make(dest):
 sealed()
 fonts.registerFont(TTFont('serif',str(G/'LiberationSerif-Bold.ttf')))
 fonts.registerFont(TTFont('sans',str(G/'LiberationSans-Regular.ttf')))
 dest.mkdir(exist_ok=False)
 out={}
 for i,t in enumerate(rotations):
  cards=rotation(i)
  p=dest/('Hypertext-Hand-'+t+'.pdf')
  c=Canvas(str(p),pagesize=(792,612),pageCompression=0,invariant=1,initialFontName='sans')
  c.setTitle('Hypertext    /    Reading proof 03    /    Hand '+t)
  c.setAuthor('Hypertext')
  c.setSubject('Private reading sample with mixed layouts. Keep separate from the game.')
  for back in (False,True):
   caption(c,back,t)
   for j in range(8):
    k,o=cards[4*(j//4)+3-j%4 if back else j]
    im=picture(k,'back' if back else o)
    c.drawImage(ImageReader(im),36+180*(j%4),306-252*(j//4),180,252)
   c.showPage()
  c.save()
  out[t]=dict(cards=[dict(card=k,label=label(k),option=o) for k,o in cards],sha=sha(p),file=p.name)
  print(t,p.stat().st_size,out[t]['sha'][:16],flush=True)
 save(dest/'key.json',out)
if __name__=='__main__':
 import re
 for sub in sys.argv[1:]:
  need(re.fullmatch('hands[0-9]{2}',sub))
  make(D/sub)
