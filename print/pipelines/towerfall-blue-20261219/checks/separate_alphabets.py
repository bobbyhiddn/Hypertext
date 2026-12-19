from pathlib import Path
import csv, hashlib, os, shutil, zipfile, ast, re
base=Path.cwd()
pack=Path('Hypertext-Towerfall')
zfile=pack.with_suffix('.zip')
archive=Path('checks/before-alphabet-split')
archive.mkdir(exist_ok=True)
def digest(data):return hashlib.sha256(data).hexdigest()
def replace(s,a,b):
 assert s.count(a)==1,a
 return s.replace(a,b)
def rows(f):
 with (pack/f).open(encoding='utf-8-sig',newline='') as inf:return list(csv.DictReader(inf))
order=Path('ORDER.txt').read_text()
assert order==(pack/'ORDER.txt').read_text()
order=replace(order,'''  in the editor and cart. If necessary, keep the two chipboard sets together
  as a separate private item in the same cart. Avoid duplicating them.''','''  in the editor and cart. Keep track of all three punchout sets if the
  printer packs them separately. Count Hebrew, Greek and Bullseye once each.''')
a,b=order.index('04   THE LETTERS'),order.index('These ¾-inch coins')
order=order[:a]+'''04   THE LETTERS     /     TWO MEDIUM CIRCLE CHIT SETS

Use two separate sets in the same game. Set each quantity to one.
Keep any letters already in the correct set. Check before adding a set.

Hebrew Letters     Upload/Letters/Hebrew    H01 through H22    22 coins
Greek Letters      Upload/Letters/Greek     G01 through G24    24 coins

In both sets, choose Component for Back From. Give each letter one copy.
Match each Face and Back by code in Letters.csv. Each image is 300 × 300.
Reopen each set separately. Check all 22 Hebrew pairs and all 24 Greek
pairs against their folders. Confirm each code appears exactly once.

'''+order[b:]
a,b=order.index('$7.40. Four'),order.index('PRINTER REFERENCES')
order=order[:a]+'''$7.40. The earlier $54.23 total assumed a shared sheet for the punchouts.
Check the live price with both alphabet sets and the Bullseye in place.
Confirm packing, shipping, tax and finishes before ordering.

'''+order[b:]
src=Path('indexer.py')
note='''<div class=verify><span class=tag>TWO MEDIUM CIRCLE CHIT SETS</span>
 <p><b>Hebrew Letters</b> · H01–H22 · 22 coins<br>
 <b>Greek Letters</b> · G01–G24 · 24 coins</p>
 <p>Use one set per alphabet and one copy per letter. Choose Component for Back From. Reopen each set and check every face and back by code. The two Wreaths share a separate Bullseye.</p></div>'''
def insert(s):return replace(s,'<h2>Upload checklist</h2>','<h2>Upload checklist</h2>\n '+note)
source=insert(src.read_text())
ast.parse(source)
html=insert((pack/'START-HERE.html').read_text())
for lang,n in [('Hebrew',22),('Greek',24)]:
 group=[r for r in rows('Letters.csv') if r['Alphabet']==lang]
 inv=[r for r in rows('Inventory.csv') if r['Set or folder']=='Medium Circle Chits · '+lang]
 assert [r['Code'] for r in group]==[lang[0]+'%02d'%j for j in range(1,n+1)]
 assert len(inv)==n and ('Medium Circle Chits · '+lang+' &nbsp;·&nbsp; '+str(n)) in html
 for x,y in zip(group,inv):
  assert x['Quantity']==y['Quantity']=='1' and y['Component'].split()[0]==x['Code']
  for face,field in [('Face','First'),('Back','Second')]:
   path='Upload/Letters/'+lang+'/'+x['Code']+'-'+x['Name']+'-'+face+'.png'
   assert x[face+' PNG']==y[field+' PNG']==path and path in html,path
 print(lang,n,'matching pairs')
inventory=rows('Inventory.csv')
refs=[(row[col+' PNG'],row['SHA256 '+col.lower()]) for row in inventory for col in ['First','Second'] if row[col+' PNG'] and not (col=='Second' and row['Second field']=='Deck back')]
png={p.relative_to(pack).as_posix():digest(p.read_bytes()) for p in (pack/'Upload').rglob('*.png')}
assert len(png)==222 and len(refs)==223 and dict(refs)==png and all(png[k]==d for k,d in refs)
contents={pack/'ORDER.txt':order.encode(),pack/'START-HERE.html':html.encode()}
sums=pack/'SHA256SUMS'
files=sorted(p for p in pack.rglob('*') if p.is_file())
def data(p):return contents[p] if p in contents else p.read_bytes()
contents[sums]=''.join(digest(data(p))+'  '+str(p.relative_to(pack))+'\n' for p in files if p!=sums).encode()
assert len(files)==233
new=Path('checks/alphabets.zip.build')
with zipfile.ZipFile(zfile) as old,zipfile.ZipFile(new,'w',compression=zipfile.ZIP_STORED) as out:
 assert set(old.namelist())==set(map(str,files))
 for p in files:
  assert old.read(str(p))==p.read_bytes(),p
  out.writestr(str(p),data(p))
with zipfile.ZipFile(new) as z:
 assert z.testzip()==None and len(z.namelist())==len(files)
 for p in files:assert z.read(str(p))==data(p)
contents.update({src:source.encode(),Path('ORDER.txt'):order.encode()})
for p in list(contents)+[zfile]:
 q=archive/p
 q.parent.mkdir(exist_ok=True,parents=True)
 if not q.exists():os.link(p,q)
 else: assert q.read_bytes()==p.read_bytes()
for p,v in contents.items():
 temp=p.with_suffix(p.suffix+'.new')
 temp.write_bytes(v)
 temp.replace(p)
new.replace(zfile)
print('Verified 223 placements and 222 unchanged upload images, 233 archive entries. Guide, checklist and checksums refreshed.')

