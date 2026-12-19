"""Download from a verified, focused editor field. No session or browser storage access."""
from live_ui import *
from blue_inventory import BLUE,prev
import chromium_files as saved
from deck_ui import download_event
from verify import compare
import hashlib,json
KEY='Insert-outside'
def kit():
 need(ledger.KIT==BLUE,'wrong kit')
 return ledger.current()
def active(t,d):
 w=window()
 u=uri(d)
 need(u.startswith(GAME+'/') and doc(w)==d and state(d,25) and state(t,8),'inactive editor or control')
 scroll(t)
 if not state(t,12):
  check()
  call(t,'GrabFocus',interface='Component')
  time.sleep(.25)
 need(doc(window())==d and uri(d)==u and state(t,12) and state(t,25),'control not focused')
def insert(d,D):
 row=D[KEY]
 need(uri(d)==row['editor_path']==INSERT,'wrong insert')
 rows=scan(d)
 names=[text(t) for p,r,n,t in rows if r in ('entry','text') and n=='Name']
 qty=[text(t) for p,r,n,t in rows if r=='spin button' and 'Copies of Small Stout Tarot Insert' in n]
 need(names==[row['editor_name']] and qty==['1'],'insert name or quantity changed')
 need(sum(n=='Download' and r=='button' for p,r,n,t in rows)==1 and sum(r=='image' and n=='preview' for p,r,n,t in rows)==1,'missing preview or download')
 need(any(row['dimensions'] in n and 'upload' in n.lower() for p,r,n,t in rows),'insert dimensions changed')
 return one(component(d),'button','Download')
def record(D,key,phase,p):
 row=D[key]
 need(p.resolve()==p and p.is_file() and p.parent==Path('/home/cap/Downloads') and 0<p.stat().st_size<75000000,'unexpected file')
 args=(D,key,row['editor_path'],row['editor_name'],row['field'],phase)
 path=saved.incoming(*args)
 blob=p.read_bytes()
 with path.open('xb') as f:f.write(blob)
 out=saved.record(*args,path)
 if key==KEY and phase=='original':
  old={'digest':ledger.sha(prev(key)),'dimensions':row['dimensions'],'expected':str(prev(key))}
  test=compare(old,blob)
  print('compared to green',test)
  ledger.log(key,prior_edition_comparison=test,prior_edition='towerfall-20261219')
 print(key,phase,out,flush=True)
 ledger.export()
 if phase=='reopened':need(out in saved.MATCHES,'saved art differs')
 return out
def media(d):
 a=call(d,'GetAttributes',interface='Document')
 u=urlsplit(uri(d))
 ok=(u.netloc in ['www.thegamecrafter.com','files.thegamecrafter.com'] or
    (u.netloc=='s3.amazonaws.com' and u.path.split('/')[1] in ('tgc','thegamecrafter','gamecrafter','thegamecrafter.com','www.thegamecrafter.com','files.thegamecrafter.com')))
 return ok and u.scheme=='https' and str(a.get('MimeType','')).lower() in ['image/png','image/jpeg','image/webp'] and len(kids(d))==1 and role(kids(d)[0])=='image'
def download(d,D,key,phase,b):
 r=D[key]
 saved.location(D,key,uri(d),r['editor_name'],r['field'],phase)
 need(b and role(b)=='button' and name(b)=='Download','need exact download')
 w=window()
 active(b,d)
 with download_event() as done:
  need(doc(w)==d and uri(d)==r['editor_path'] and state(b,12),'lost editor')
  ledger.log(key,action='Download pressed',phase=phase,source=r['editor_path'],field=r['field'])
  press(b)
  try:p=done(6)
  except RuntimeError as e:
   check()
   print(str(e))
   pic=doc(w)
   print('image from printer',media(pic),'same editor',uri(pic)==r['editor_path'],'document empty',not uri(pic))
   if media(pic):
    print('title contains dimensions',all(n in name(pic) for n in r['dimensions'].split('x')))
    print('image role and state',role(kids(pic)[0]),flags(kids(pic)[0]))
   return None
  need(doc(w)==d and uri(d)==r['editor_path'],'check download association')
  return record(D,key,phase,p)
def brief(d):
 need(uri(d)==INSERT,'wrong page')
 out=[INSERT,ledger.now()]
 for p,r,n,t in scan(d):
  if p.split('.')[1] not in ('3','4','5','6','7','8'):continue
  if n or r in ('entry','spin button','image'):
   out.append(' '.join([p,r,n[:145],text(t)[:65] if r in ('spin button','entry') else '']).strip())
 print(*out[:34],sep='\n')
 Path('insert-chrome-'+str(time.time_ns())+'.txt').write_text('\n'.join(out)+'\n')
