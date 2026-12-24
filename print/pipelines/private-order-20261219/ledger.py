"""One row per physical image slot, plus append-only evidence of actions and saved state."""
import csv,datetime,hashlib,json,os,re
from pathlib import Path
from PIL import Image,ImageChops
from collections import Counter
from stage import KIT,ROOT,ORIGIN
HERE=Path(__file__).resolve().parent
EVENTS=HERE/'evidence.jsonl'
def now():
 return datetime.datetime.now().astimezone().isoformat(timespec='seconds')
def rows(fn):return list(csv.reader((KIT/fn).open(encoding='utf-8-sig')))[1:]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def make():
 letters={x[0]:x for x in rows('Letters.csv')}
 assert len(letters)==46
 out={}
 for group,title,side1,side2,path1,path2,q,hash1,hash2 in rows('Inventory.csv'):
  assert q=='1' or (not q and 'deck back' in group)
  if group.startswith('Words'): part='Words'; code='W-back' if not q else title[:4]; size=(825,1125)
  elif group.startswith('Lots'): part='Lots'; code='L-back' if not q else title[:4]; size=(825,1125)
  elif group=='Tarot Folio Set':part='Tarot';code={'First Chapter':'Learn','At the Table':'Table'}[title];size=(3375,1500)
  elif group=='Small Stout Box':part=code='Box';size=(3600,3000)
  elif group=='Small Stout Tarot Insert':part=code='Insert';size=(3525,4725)
  elif group.startswith('Medium Circle Chits'):
   part='Letters';code=title[:3];size=(300,300)
   assert letters[code][5:]==[path1,path2,'1'] and all(Path(p).name.startswith(code+'-') for p in [path1,path2])
  else:
   assert group=='Bullseye Chit' and path1==path2
   part=code='Rings';size=(375,900)
  for side,path,digest in ((side1,path1,hash1),(side2,path2,hash2)):
   if not path or side=='Deck back':continue
   p=KIT/path
   assert p.resolve()==p and p.is_relative_to(KIT/'Upload') and p.suffix=='.png' and sha(p)==digest
   with Image.open(p) as im:
    assert im.format=='PNG' and im.size==size
   key=code if code.endswith('-back') or side=='Face' and part in ('Words','Lots') else code+'-'+side.lower()
   assert key not in out
   out[key]=dict(slot=key,part=part,title=title,field=side,expected=path,digest=digest,dimensions='%dx%d'%size,editor_name='',editor_path='',quantity='',back_from='',status='unverified',proof='unknown',evidence='',saved_sha256='',time='')
 assert len(out)==223 and len(set(r['expected'] for r in out.values()))==222
 return out
def inventory(out):
 for fn,letter,total,prefix in [('words-first','W',90,'card_'),('lots-loaded','L',30,'lot_')]:
  lines=(HERE/(fn+'.txt')).read_text().splitlines()
  url=lines[0]
  assert url.startswith(ORIGIN+ROOT+'/PokerDeck/')
  choices=json.loads((HERE/(fn+'-choices.json')).read_text())
  assert choices==['All Cards']+['Deck']*total
  assert any('All '+str(total)+' cards from the deck' in x for x in lines)
  assert sum('image preview' in x for x in lines)==total+1 and sum('button Has been proofed.' in x for x in lines)==total+1
  names=[x.split('entry Name ')[1] for x in lines if 'entry Name ' in x]
  assert names[1:]==[prefix+'%03d'%i for i in range(1,total+1)]
  assert [x.split('this Card ')[1] for x in lines if 'spin button Quantity of this Card ' in x]==['1']*total
  for i,name in enumerate(names):
   key=letter+'%03d'%i if i else letter+'-back'
   out[key].update(editor_name=name,editor_path=url,quantity='1',back_from='Deck',status='existing art unverified',proof='previously proofed',evidence=fn+'.txt',time=lines[1])
 ins=(HERE/'insert-before.txt').read_text().splitlines()
 assert '/SmallStoutTarotInsert/' in ins[0] and not any('image preview' in x for x in ins)
 out['Insert-outside'].update(status='blank at inventory',editor_path=ins[0],quantity='1',editor_name='Untitled Small Stout Tarot Insert',evidence='insert-before.txt',time=ins[1])
 for r in out.values():
  if not r['editor_path']:r.update(status='component absent at inventory',evidence='before.txt')
 return out
def log(key,**fields):
 assert 'slot' not in fields
 with EVENTS.open('a',encoding='utf-8') as f:
  f.write(json.dumps(dict(slot=key,time=now(),**fields),ensure_ascii=False)+'\n')
  f.flush()
  os.fsync(f.fileno())
def current():
 data=inventory(make())
 if EVENTS.exists():
  for line in EVENTS.read_text().splitlines():
   e=json.loads(line)
   data[e['slot']].update({k:v for k,v in e.items() if k in data[e['slot']]})
 return data
def export():
 data=current()
 report=HERE/'Image-checks.csv'
 tmp=HERE/'Image-checks.new'
 with tmp.open('w',encoding='utf-8-sig',newline='') as f:
  writer=csv.DictWriter(f,list(next(iter(data.values()))))
  writer.writeheader()
  writer.writerows(data.values())
 tmp.replace(report)
 print(len(data),Counter(x['status'] for x in data.values()))
 return data
if __name__=='__main__':export()
