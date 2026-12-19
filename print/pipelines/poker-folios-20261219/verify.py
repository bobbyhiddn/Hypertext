"""Audit the two physical sides, all 16 panels and their order in each PDF."""
from pathlib import Path
import csv, hashlib, json, re, subprocess
from PIL import Image, ImageChops, ImageStat
from panels import A,B,grids
from io import BytesIO
D=Path(__file__).resolve().parent
C=D/'checks'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def readpdf(p,n,pts):
 info=subprocess.check_output(['pdfinfo',str(p)],text=True)
 assert int(re.search('Pages: +([0-9]+)',info).group(1))==n
 assert tuple(map(float,re.search('Page size: +([.0-9]+) x ([.0-9]+)',info).groups()))==pts
 listing=subprocess.check_output(['pdfimages','-list',str(p)],text=True).splitlines()[2:]
 assert all(x.split()[12:14]==['300','300'] for x in listing),listing[0]
 return len(listing)
def render(p,i):
 b=subprocess.check_output(['pdftoppm','-f',str(i),'-l',str(i),'-singlefile','-r','300',str(p)])
 return Image.open(BytesIO(b)).convert('RGB')
def mae(im,ref):
 # Compare quarter-size grayscale to tolerate subpixel antialiasing at a trim line.
 return round(ImageStat.Stat(ImageChops.difference(im.convert('L').resize((188,263)),ref.convert('L').resize((188,263)))).mean[0],3)
g=json.loads((C/'layout.json').read_text())
assert g['guides']==dict(Face='f9ec46723c9e8196944cf882619aad22ca6e4e36a7b77cf43bfd446be17b9400',Back='7d7743c8a045314e948df214fab7eee0a9da28340e730cddbf58b7b22634414f')
for side,n in [('Face',3116003182),('Back',3265563072)]:
 p=Path('/home/cap/.hermit/primes/cap/operator-media')/f'op-img-{n}.png'
 assert sha(p)==g['guides'][side]
 im=Image.open(p).convert('RGBA')
 assert im.size==(3075,1125)
 for x in (787,1537,2287):
  assert all(im.getpixel((x,y))[1]>im.getpixel((x,y))[0] for y in [270,810])
assert not g['errors'] and len(g['sizes'])==14
texts=g['text'];assert len(set(q['panel'] for q in texts))==16
assert min(row[2] for row in g['sizes'])>=37
gap=min(min(l,t,750-r,1050-b) for l,t,r,b in [q['box'] for q in texts])
assert gap>38
assert set(g['files'])=={p.name for p in (D/'Upload').iterdir()}
proof=D/'Hypertext-Fold-Test.pdf';reader=D/'Hypertext-Read.pdf'
assert readpdf(proof,2,(792,612))==4
assert readpdf(reader,16,(180,252))==16
results=[];check={}
for side,word in enumerate(['Face','Back']):
 page=render(proof,side+1)
 assert page.size==(3300,2550),page.size
 for idx,label in enumerate(['Learn','Table']):
  name=f'{idx+1}-{label}-{word}.png'
  path=D/'Upload'/name
  with Image.open(path) as fp: fp.verify()
  raw=Image.open(path)
  assert raw.format=='PNG' and raw.size==(3075,1125) and raw.mode=='RGB'
  assert all(abs(v-300)<0.1 for v in raw.info['dpi'])
  cleaned=raw.transpose(Image.Transpose.ROTATE_180) if side else raw.copy()
  normal=Image.open(C/name)
  assert ImageChops.difference(normal,cleaned).getbbox() is None
  check[name]=dict(upload_sha256=sha(path),turn_to_read=180*side)
  for j in range(4):
   x,y=150+j*750,150+1200*idx
   crop=page.crop((x,y,x+750,y+1050))
   k=38+j*750; orig=cleaned.crop((k,38,k+750,1088))
   pn=side*4+j+1; rpn=idx*8+pn
   rd=render(reader,rpn)
   assert rd.size==(750,1050)
   a=mae(crop,orig);b=mae(rd,orig)
   wrong=mae(crop,orig.transpose(Image.Transpose.ROTATE_180))
   assert a<10 and b<10 and a*2<wrong,(rpn,a,b,wrong)
   results.append(dict(name=label,panel=pn,pdf_page=rpn,proof_mae=a,reader_mae=b,upside_down_mae=wrong))
print('Template digests and crease centers match. Minimum text clearance',gap,'px.')
print('Corrected backs and faces equal design pixel for pixel.')
print('Compared',len(results),'panel pairs at 300 ppi. Worst proof / reader mean error', max(q['proof_mae'] for q in results),max(q['reader_mae'] for q in results),'of 255.')
# With a horizontal page turned about the short edge, 01 backs 08 and 04 backs 05.
assert [(int((3300-(150+750*j+375)-150)//750)+5) for j in range(4)]==[8,7,6,5]
# Pleat both ends under their neighbor, then fold the two inside faces together.
L=[(2,7),(8,1)];R=[(3,6),(5,4)]
stack=[(b,a) for a,b in reversed(L)]+R
assert stack==[(1,8),(7,2),(3,6),(5,4)]
assert B[3][1]=='Score once' and A[3][1]=='Keep BUILD?'
a0=D.parent/'parchment-20261215/Parchment'
rows=list(csv.DictReader((a0/'Inventory.csv').open(encoding='utf-8-sig')))
assert len(rows)==122 and all(sha(a0/r['PNG file'])==r['SHA-256'] for r in rows)
assert [sum(r['Deck']==deck and r['Use as']=='Front' and r['Quantity']=='1' for r in rows) for deck in ('Words','Lots')]==[90,30]
assert all(sha(Path(q['file']))==q['sha256'] for q in g['art'].values())
out=dict(inputs=g['guides'],files=check,panels=results,landscape_print_pixels=[3300,2550],panel_pixels=[750,1050],dpi=300,fold_stack=stack,min_text_clearance_px=gap,body_pt=sorted({round(t[2]*.24,2) for t in g['sizes']}),text_runs=len(texts),source_deck_files=len(rows),pdfs={p.name:sha(p) for p in (proof,reader)})
(C/'verified.json').write_text(json.dumps(out,indent=2)+'\n')
print('Outside panels',stack[0][0],stack[-1][1], 'at',750/300,'by',1050/300,'inches. Body point sizes',out['body_pt'])
print('Source deck files checked',len(rows))
