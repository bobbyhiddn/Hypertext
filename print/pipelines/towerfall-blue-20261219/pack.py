from tower import *
import zipfile,io,shutil,re,collections,subprocess
from indexer import page
from piececheck import audit,rows
from export import checkguide,sheets
from packing import coordinates
from html.parser import HTMLParser
pack=D/'Hypertext-Towerfall';up=pack/'Upload';archive=D/'Hypertext-Towerfall.zip'
ledger=[]
def join(k,desc,a,b,x,y=''):
 ledger.append([k,desc,a,b,'Upload/'+x,'Upload/'+y if y else ''])
def make():
 for src,folder in [(K/'Upload',up),(D/'Upload',up/'Folios'),(P,up/'Box'),(D/'Pieces',up),(D/'Proofs',pack/'Proofs')]:
  shutil.copytree(src,folder,dirs_exist_ok=True)
 shutil.copyfile(D/'ORDER.txt',pack/'ORDER.txt')
 for k,r in inv.items():
  key=k[0];deck=r['Deck']
  dest=r['PNG file'].removeprefix('Upload/')
  if k.endswith('000'):join(deck+' · deck back',deck+' back','Back','',dest)
  else:
   assert r['Quantity']=='1' and r['Back from']==Path(inv[key+'000']['PNG file']).name
   join(deck+' · '+Path(dest).parent.name,k.upper()+'  '+r['Label'],'Face','Deck back',dest,inv[key+'000']['PNG file'][7:])
 for i,q,name in [(1,'Learn','First Chapter'),(2,'Table','At the Table')]:
  join('Tarot Folio Set',name,'Face','Back',f'Folios/{i}-{q}-Face.png',f'Folios/{i}-{q}-Back.png')
 join('Small Stout Box','Printed box','Top','Bottom','Box/Box-Top.png','Box/Box-Bottom.png')
 join('Small Stout Tarot Insert','Printed insert','Outside','','Box/Insert-Outside.png')
 with (pack/'Letters.csv').open('w',encoding='utf-8-sig',newline='') as fl:
  wr=csv.writer(fl);wr.writerow(['Code','Alphabet','Name','Face letter','Back letter','Face PNG','Back PNG','Quantity'])
  for r in rows:
   code=r['language'][0]+('%02d'%r['number']);a,b=r['files']
   wr.writerow([code,r['language'],r['name'],a['glyph'],b['glyph'],'Upload/'+a['file'],'Upload/'+b['file'],1])
   join('Medium Circle Chits · '+r['language'],code+'  '+r['name'],'Face','Back',a['file'],b['file'])
 join('Bullseye Chit','Two Wreaths and starter','Face','Back','Wreaths/Both-Rings.png','Wreaths/Both-Rings.png')
 with (pack/'Inventory.csv').open('w',encoding='utf-8-sig',newline='') as fl:
  wr=csv.writer(fl);wr.writerow(['Set or folder','Component','First field','Second field','First PNG','Second PNG','Quantity','SHA256 first','SHA256 second'])
  for x in ledger:wr.writerow(x+['' if x[0].endswith('deck back') else 1,sha(pack/x[4]),sha(pack/x[5]) if x[5] else ''])
 page(pack,ledger)
class Check(HTMLParser):
 def handle_starttag(self,tag,attrs):
  for a,b in attrs:
   if a in ['href','src']:assert (pack/b.split('#')[0]).is_file(),b
def verify():
 Check().feed((pack/'START-HERE.html').read_text())
 assert set(p.relative_to(pack).as_posix() for p in up.rglob('*.png'))=={k for row in ledger for k in row[4:] if k}
 assert len(ledger)==173 and len(inv)==122 and len(rows)==46
 orig={('w' if v['deck']=='cards' else 'l')+'%03d'%v['id']:v for v in allcards}
 for k,r in inv.items():
  p=pack/r['PNG file'];v=orig[k]
  assert sha(p)==r['SHA-256'] and (p.read_bytes()==(K/r['PNG file']).read_bytes())
  if k[0]=='l' or k.endswith('000'):assert sha(p)==v['print_sha256']==sha(R/v['print'])
  else:
   for v in ['printA','printB']:assert sha(p)==sha(H/('parchment-20261215/'+v+'/export/'+k+'.png'))
 for n in (0,1):
  test=I.open(K/inv['wl'[n]+'000']['PNG file']).convert('RGB').crop((66,45,759,1079))
  assert not ImageChops.difference(test,back(n).resize(test.size,lan)).getbbox()
 for k in sheets:checkguide(k)
 audit()
 assert len(json.loads((C/'checked-guides.json').read_text())['panels'])==16
 expected=dict(Words=(825,1125),Lots=(825,1125),Box=(3600,3000),Folios=(3375,1500),Letters=(300,300),Wreaths=(375,900))
 pieces=collections.Counter()
 for p in up.rglob('*'):
  if not p.is_file():continue
  column=p.relative_to(up).parts[0];sz=(3525,4725) if p.name=='Insert-Outside.png' else expected[column]
  with I.open(p) as im:
   assert im.format=='PNG' and im.mode=='RGB' and im.size==sz
   if column not in ['Words','Lots']:assert all(abs(v-300)<.1 for v in im.info['dpi'])
   im.verify()
  pieces[column]+=1
 assert pieces==dict(Words=91,Lots=31,Box=3,Folios=4,Letters=92,Wreaths=1)
 assert sorted(x[0] for i in range(3) for x in coordinates(i))==list(range(-3,46))
 print('PNG counts',pieces)
 for fn,num in [('Packing',4),('Cut-Test',2),('Fold-Test',4),('Reader',16)]:
  out=subprocess.check_output(['pdfinfo',str(pack/('Proofs/Hypertext-'+fn+'.pdf'))],text=True)
  assert int(re.search('Pages: +([0-9]+)',out).group(1))==num
def seal():
 def files():return sorted(q for q in pack.rglob('*') if q.is_file())
 sums=pack/'SHA256SUMS'
 sums.write_text(''.join(sha(p)+'  '+p.relative_to(pack).as_posix()+'\n' for p in files() if p!=sums))
 wanted={p.relative_to(D).as_posix():p for p in files()}
 assert len(wanted)==233,len(wanted)
 with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED) as z:
  for key,p in wanted.items():z.write(p,key)
 with zipfile.ZipFile(archive) as z:
  assert z.testzip()==None and len(set(k.casefold() for k in z.namelist()))==len(wanted)==len(z.namelist())
  for key,p in wanted.items():assert z.read(key)==p.read_bytes()
 print('Archive OK',archive.name,len(wanted),archive.stat().st_size,sha(archive)[:16])
if __name__=='__main__':make();verify();seal()
