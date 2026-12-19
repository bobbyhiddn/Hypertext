from pathlib import Path
from collections import Counter
from PIL import Image
import hashlib,json,csv
kit=Path('/home/cap/deliveries/hypertext/towerfall-blue-20261219/Hypertext-Towerfall')
def read(p): return list(csv.DictReader(open(p,encoding='utf-8-sig')))
def snap(s): return json.loads(Path(s).read_text())
order=snap('order-read-1797697415329955774.json')
urls=list(order['links'])
names=list(order['links'].values())
qty=[row[3] for row in order['editor'] if row[1]=='spin button']
assert len(urls)==9 and qty==['1']*9,qty
assert [row[2] for row in order['editor'] if row[1]=='link'][1:10]==names
other=snap('other-read-1797697413719448048.json')
assert other['poker_folio']==urls[0] and any(row[2]=='0 total poker folios' for row in other['editor'])
assert {x[1]:x[2] for x in other['checks']}=={urls[i]:n for i,n in [(1,4),(4,2),(5,1),(6,2)]}
rows=read('Image-checks.csv')
D={r['slot']:r for r in rows}
assert len(rows)==len(D)==223
bygroup=[[r for r in rows if r['editor_path']==url] for url in urls]
assert [len(g) for g in bygroup]==[0,4,91,31,2,1,2,44,48]
for i,records in enumerate(bygroup):
 print(i+1,names[i],qty[i],len(records),'fields')
 for r in records:
  assert r['quantity']=='1' and r['back_from']==('Deck' if i in [2,3] else '' if i in [4,5] else 'Component')
  assert 'proof' in r['proof'].lower()
for i,fn,code,n in [(2,'W-deck-1797697362009312467.txt','W',90),(3,'L-deck-1797697367653474889.txt','L',30)]:
 data=Path(fn).read_text().splitlines()
 assert data[0]==urls[i] and 'All Cards' in data[2]
 assert [s.split(' |')[0].split(' ',1) for s in data[3:] if ' |' in s]==[[k,D[k]['editor_name']] for k in [code+'-back']+[f'{code}{v:03}' for v in range(1,n+1)]]
 assert all(r['slot'].startswith(code) for r in bygroup[i])
for i,fn,n in [(1,'Tarot-read-1797697393714534505.txt',2),(6,'Rings-read-1797697387833412221.txt',1),(7,'Hebrew-read-1797697374709387227.txt',22),(8,'Greek-read-1797697382020426055.txt',24)]:
 data=Path(fn).read_text().splitlines()
 assert data[0]==urls[i] and data[3].startswith(str(n)+' total') and 'quantity one each' in data[-1]
 assert Counter(data[4:-1])==Counter(r['editor_name'] for r in bygroup[i] if r['field']=='Face')
 assert len(set(data[4:-1]))==n
for x in read(kit/'Letters.csv'):
 for side in ['Face','Back']:
  r=D[x['Code']+'-'+side.lower()]
  assert r['editor_path']==urls[7 if x['Alphabet']=='Hebrew' else 8] and r['field']==side and r['expected']==x[side+' PNG'] and r['quantity']==x['Quantity']=='1'
inventory=read(kit/'Inventory.csv')
expected=[]
for x in inventory:
 for a in ('First','Second'):
  field=x[a+' field']
  if field=='Deck back':
   assert x[a+' PNG']==D[x['Component'][0]+'-back']['expected']
  elif field:
   expected.append((x['Component'],field,x[a+' PNG']))
got=[(r['title'],r['field'],r['expected']) for r in rows]
assert Counter(expected)==Counter(got),(Counter(expected)-Counter(got),Counter(got)-Counter(expected))
assert {r['expected'] for r in rows}=={p.relative_to(kit).as_posix() for p in (kit/'Upload').rglob('*.png')}
assert len(set(r['expected'] for r in rows))==222
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
for r in rows:
 a=kit/r['expected']
 b=Path(r['evidence'])
 assert b.parts[0]=='reopened' and sha(a)==r['digest'] and sha(b)==r['saved_sha256'],r['slot']
 with Image.open(a) as x,Image.open(b) as y:
  assert x.size==y.size and x.info.get('icc_profile')==y.info.get('icc_profile') and x.convert('RGBA').tobytes()==y.convert('RGBA').tobytes(),r['slot']
print('All 223 saved fields and 222 files match. Repeated artwork:',[k for k,n in Counter(r['expected'] for r in rows).items() if n>1])
print('Unique card fronts',len({r['saved_sha256'] for g in bygroup[2:4] for r in g if r['field']=='Face'}))

