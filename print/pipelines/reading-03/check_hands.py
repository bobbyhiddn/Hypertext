"""Verify each issued hand against registered print images and an independent schedule."""
from hands import *
from collections import Counter
from tempfile import TemporaryDirectory
import re,xml.etree.ElementTree as ET
def tool(*a):return subprocess.check_output(a)
def verify(code,data,d):
 p=d/data['file']
 need(sha(p)==data['sha'] and p.name=='Hypertext-Hand-'+code+'.pdf',p)
 info=tool('pdfinfo',p).decode()
 need('792 x 612 pts' in info and re.search(r'Pages:\s+2\b',info))
 listing=tool('pdfimages','-list',p).decode().splitlines()[2:]
 raw=p.read_bytes()
 points=re.findall(rb'180 0 0 252 (\d+) (\d+) cm',raw)
 need(len(listing)==len(points)==16)
 for x in (612,684,756):need(raw.count(f'{x} 25 m {x} 35 l'.encode())==2)
 need(raw.count(b'612 30 m 756 30 l')==2)
 for x in (36,216,396,576,756):
  for y,s in ((54,-1),(558,1)):need(raw.count(f'{x} {y+2*s} m {x} {y+9*s} l'.encode())==2)
 for y in (54,306,558):
  for a,b in ((26,34),(758,766)):need(raw.count(f'{a} {y} m {b} {y} l'.encode())==2)
 xml=ET.fromstring(tool('pdftotext','-bbox',p,'-'))
 pages=xml.findall('.//{*}page')
 need(len(pages)==2)
 for index,pg in enumerate(pages):
  terms=pg.findall('.//{*}word')
  phrase=''.join(t.text for t in terms)
  for q in ('HAND'+code,'READINGPROOF03','100%','2inches','BACKS' if index else 'FACES'):
   need(q in phrase,q,phrase)
  for t in terms:
   x,y,X,Y=[float(t.attrib[n]) for n in ['xMin','yMin','xMax','yMax']]
   need(x>=25 and X<=767 and (Y<44 or y>568) and y>14 and Y<=598,t.text,x,y,X,Y)
 cards=data['cards']
 need([a['card'] for a in cards[-1:]]==['l027'])
 need({a['card'] for a in cards}==set(picks))
 need({a['option'] for a in cards[:7]}==set(codes))
 with TemporaryDirectory(dir=D) as scratch:
  tool('pdfimages',p,Path(scratch)/'test')
  files=sorted(Path(scratch).glob('test-*.ppm'))
  need(len(files)==16)
  for n,(f,line,pt) in enumerate(zip(files,listing,points,strict=True)):
   rec=line.split();pos=n%8
   need(int(rec[0])==n//8+1 and int(rec[1])==n)
   need(rec[3:6]==['750','1050','rgb'] and rec[12:14]==['300','300'])
   need(tuple(map(int,pt))==(36+180*(pos%4),306-252*(pos//4)))
   a=cards[pos if n<8 else [3,2,1,0,7,6,5,4][pos]]
   k,o=a['card'],a['option']
   need(a['label']==old[k]['label'])
   if n>=8:expected=catalog['backs'][k[0]+'000']['trim']
   elif o=='C':
    src=C/old[k]['print']
    need(sha(src)==old[k]['print_sha256'])
    expected=rgb(Image.open(src).convert('RGB').crop((37,37,787,1087)))
   else:expected=case[o][k]['trim']
   with Image.open(f) as im:need(im.mode=='RGB' and im.size==(750,1050) and rgb(im)==expected,k,o,n)
def check(first,second):
 sealed()
 manifest=lambda path:{p.name:sha(p) for p in path.iterdir() if p.is_file()}
 x=manifest(first)
 need(len(x)==8 and x==manifest(second))
 data=load(first/'key.json')
 need(set(data)==set(rotations))
 count=Counter()
 positions=Counter()
 for t,r in data.items():
  verify(t,r,first)
  for i,a in enumerate(r['cards']):
   count[a['card'],a['option']]+=1
   if i<7:positions[a['card'],i]+=1
  print('Verified hand',t,flush=True)
 need(count==Counter((k,c) for k in picks for c in codes))
 need(positions==Counter((k,j) for k in picks[:7] for j in range(7)))
 result=dict(files=x,duplex=7,placements=112,words=49,lots=7,back_Lot_slot=5,stock=None)
 save(D/'hands-check.json',result)
 print('7 balanced hands, 112 printed placements and 14 rulers, including Lot on reverse at position 5.')
if __name__=='__main__':check(D/'hands01',D/'hands02')
