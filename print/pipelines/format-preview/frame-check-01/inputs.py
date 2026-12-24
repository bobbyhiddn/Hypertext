"""Check the real print masters, trace the lettering and place only finished trims."""
from pathlib import Path
import io, json, hashlib, subprocess, sys, csv
from PIL import Image, ImageChops
from reportlab import rl_config
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import stringWidth
D=Path(__file__).resolve().parent
F=D.parent
R=Path('/home/cap/Code/Hypertext/.worktrees/christmas-2026')
C=F.parent/'christmas-2026'/'checks'
def read(p):return json.loads(p.read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):return sha(p.read_bytes())
def rgb(p):
 with Image.open(p) as im:return im.convert('RGB')
def check(cond,*detail):
 if not cond:raise ValueError(detail)
def git(*args):return subprocess.check_output(['git',*args],cwd=R).decode().strip()
def data(im):return sha(im.tobytes())
def dimensions(b):return b[2]-b[0],b[3]-b[1]
bleed=(37,37,787,1087)
trim=(750,1050)
picks={3:'MIGHTY',4:'SCATTER',15:'SPEAK',65:'PELEG'}
def sources():
 rows=read(C/'deck.json')
 pairs={q[0]['id']:q[2] for q in read(F/'paired.json')}
 check(len(rows)==len(pairs)==122)
 media=Path(git('rev-parse','--git-common-dir'))/'lfs/objects'
 out={};pics={};records={}
 for r in rows:
  n=r['id'];k=('w' if r['deck']=='cards' else 'l')+f'{n:03}'
  path=R/r['print'];src=R/r['source']
  check(digest(src)==r['source_sha256'] and digest(path)==pairs[k][1]==r['print_sha256'],k)
  check(k not in out,k)
  out[k]=digest(path)
  if r['deck']!='cards' or n not in picks:continue
  title=picks[n];check(title==r['label'])
  pre=git('show','66980122:'+r['print']).split('sha256:')[1].split()[0]
  old=media/pre[:2]/pre[2:4]/pre
  check(digest(old)==pre==pairs[k][0])
  original=rgb(src);check(original.size==(1024,1536))
  fits=[];cells=[]
  for p,scale in [(old,min(675/1024,975/1536)),(path,min((750-38)/(1024-88),(1050-38)/(1536-32)))]:
   page=rgb(p);check(page.size==(825,1125))
   face=page.crop(bleed)
   w,h=[round(scale*j) for j in original.size]
   x=(825-w)//2-37;y=(1125-h)//2-37
   check(min(x,y,750-w-x,1050-h-y)>=0)
   image=original.resize((w,h),Image.Resampling.LANCZOS)
   mat=Image.new('RGB',page.size,page.getpixel((0,0)))
   mat.paste(image,(x+37,y+37))
   check(data(mat)==data(page),'frame differs',k,w,h)
   fits.append(dict(master=digest(p),trim=data(face),art=[w,h],outside_art_LTRB=[x,y,750-w-x,1050-h-y],scale=scale))
   cells.append(face)
  check([q['art'] for q in fits]==[[650,975],[689,1034]])
  file=title+'.png'
  if n==3:
   a=F/'mighty-study-01'/'v1';b=a.parent/'v2'
   measurements=a/'measurements.json'
   m=read(measurements);par=F/'mighty-parchment-01'/'first'
   prev=read(par/'checks.json');tiles=prev['tiles']
   check(prev['gain']==20 and digest(a/file)==m['outputs'][file])
   check(digest(a/'MIGHTY-study.png')==m['outputs']['MIGHTY-study.png'])
   check(digest(par/'MIGHTY-comparison.png')==m['source'])
   check(rgb(a/'MIGHTY-study.png').crop((810,109,1560,1159))==rgb(a/file))
   check(rgb(par/'MIGHTY-comparison.png').crop((810,109,1185,1159))==rgb(a/file).crop((0,0,375,1050)))
  else:
   a=F/'wordy-study-01'/'proof';b=a.parent/'repeat'
   measurements=a/(k+'.json')
   m=read(measurements);tiles=m['ability']
   check(digest(a/file)==m['sha256'] and not m['issues'])
   check(len(m['card']['TRIVIA_BULLETS'])==3)
   check(' '.join(t['word'] for line in tiles[1:] for t in line)==m['card']['ABILITY_TEXT'])
  check(digest(a/file)==digest(b/file) and digest(measurements)==digest(b/measurements.name))
  cols=rgb(a/file);check(cols.size==trim)
  check(all(t['scale']==1.2 for line in tiles for t in line))
  check(all(dimensions(t['src'])==dimensions(t['dst']) for t in m['fields']))
  check(all(t['missed']==0 and t['print'][1]>=t['print'][0] for t in m['checks']))
  box=ImageChops.difference(cells[1],cols).getbbox()
  check(box and box[0]>=58 and box[1]>=433 and box[2]<=702 and box[3]<=989,k,box)
  cells.append(cols)
  if n in [3,4]:pics[n]=cells
  records[k]=dict(title=title,source=digest(src),fits=fits,column_file=digest(a/file),
    column_pixels=data(cols),edit_bounds=box,study=str(a/file),placement_record=digest(measurements),
    learning_pieces_at_1x=len(m['fields']),ability_pieces_at_1_2x=sum(map(len,tiles)),physical=None)
 return pics,dict(edition=out,checked=records)
if __name__=='__main__' and sys.argv[1:]==['check']:
 pics,rec=sources()
 print(len(rec['edition']),'source/print pairs verified')
 for k,v in rec['checked'].items():print(k,[t['art'] for t in v['fits']],v['edit_bounds'],v['learning_pieces_at_1x'],v['ability_pieces_at_1_2x'])

