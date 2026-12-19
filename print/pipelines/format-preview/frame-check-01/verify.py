"""Check the PDFs with independent image extraction, page geometry and ruler length."""
from inputs import *
import re,tempfile
name='Hypertext-Print-Scale.pdf'
first=D/'proof';p=first/name
rec=read(first/'geometry.json')
check(digest(p)==rec['sha256']==digest(D/'repeat'/name))
check((first/'geometry.json').read_bytes()==(D/'repeat'/'geometry.json').read_bytes())
def run(*args):return subprocess.check_output([str(q) for q in args]).decode()
meta=run('pdfinfo',p)
check(re.search(r'Pages:\s+1\b',meta) and '792 x 612 pts' in meta and re.search(r'Page rot:\s+0',meta))
grid=[(x,y) for y in [312,48] for x in [30,222,414]]
raw=p.read_bytes()
check(b'/PrintScaling /None' in raw)
check([(int(x),int(y)) for x,y in re.findall(rb'180 0 0 252 (\d+) (\d+) cm',raw)]==grid)
def rule(x,y,u,v):
 token=f'{x} {y} m {u} {v} l'.encode()
 check(token in raw,token)
rule(618,60,762,60)
for x in (618,690,762):rule(x,54,x,66)
for x,y in grid:
 for a,i in [(x,-1),(x+180,1)]:
  for b,j in [(y,-1),(y+252,1)]:
   rule(a+2*i,b,a+5*i,b)
   rule(a,b+2*j,a,b+5*j)
text=run('pdftotext','-layout',p,'-')
for word in ['Old print','Thinner border','New columns','2 inches','100%','SCATTER','MIGHTY']:check(word in text,word)
rows=[r.split() for r in run('pdfimages','-list',p).splitlines()[2:]]
check(len(rows)==6)
for r in rows:check(r[3:6]==['750','1050','rgb'] and r[12:14]==['300','300'],r)
with tempfile.TemporaryDirectory(dir=D) as t:
 run('pdfimages',p,Path(t)/'placed')
 imgs=sorted(Path(t).glob('placed-*.ppm'))
 check(len(imgs)==6)
 for i,f in enumerate(imgs):
  key=('w003','w004')[i//3]
  record=rec['checked'][key]
  target=record['fits'][i%3]['trim'] if i%3<2 else record['column_pixels']
  check(data(rgb(f))==target,key,i)
  check(rec['positions'][i]==[int(key[1:]),i%3,*grid[i],target])
 run('pdftoppm','-r','300','-singlefile',p,Path(t)/'paper')
 paper=rgb(Path(t)/'paper.ppm');check(paper.size==(3300,2550))
 # Check both ends of the ruler at 300 dpi with two pixels of antialiasing tolerance.
 for px in [2575,2875,3175]:
  check(min(paper.getpixel((px+dx,2286))[0] for dx in [-1,0,1])<80)
 for x,y in grid:
  u=x*300//72;v=(612-y-252)*300//72
  for a,b in [(3,3),(746,3),(3,1046),(746,1046)]:check(min(paper.getpixel((u+a,v+b)))<125)
print("Identical builds. All six sources match extracted pixels, 300 ppi at 180 x 252 points. All 48 cut ticks and 144-point ruler verified. Print scaling preference is None.")
print("300 dpi render and ruler passed. Physical copy untested.",rec['sha256'][:16])

