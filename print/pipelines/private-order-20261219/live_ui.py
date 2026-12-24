"""Only the visible dedicated Chromium UI for the one private Hypertext job."""
from print_chrome import check,PROFILE,dbus,subprocess,urlsplit,ROOT,ORIGIN,time,firefox
from stage import call,name,role,children,state,text,at,Path
import desktop,ledger,re,os,contextlib
GAME=ORIGIN+ROOT
SELL=GAME+'/sell'
INSERT=GAME+'/SmallStoutTarotInsert/DBB3F8F2-FBA9-11F1-BC76-4817FB2C9385'
REG=('org.a11y.atspi.Registry','/org/a11y/atspi/accessible/root')
def need(b,msg):
 if not b:raise RuntimeError(msg)
def kids(t):
 return [x for x in children(t) if x[0] and not str(x[1]).endswith('/null')]
def pid(w):
 bus=dbus.Interface(desktop.b.get_object('org.freedesktop.DBus','/org/freedesktop/DBus',introspect=False),'org.freedesktop.DBus')
 return str(bus.GetConnectionUnixProcessID(str(w[0])))
def dedicated():
 check()
 return subprocess.run(['pgrep','-u','cap','-f','^[^ ]*/?chromium[^ ]* .*--user-data-dir='+re.escape(PROFILE)+'( |$)'],capture_output=True,text=True).stdout.split()
def window():
 pids=dedicated()
 out=[w for a in kids(REG) if name(a).lower() in ('chromium','chromium-browser','google chrome') and pid(a) in pids for w in kids(a) if role(w) in ('frame','window') and state(w,25) and 'Hypertext' in name(w)]
 need(len(out)==1,'need one dedicated window')
 return out[0]
def docs(t,z=16):
 r=role(t)
 if r in ('document web','document frame'):yield t
 elif z and r not in ('menu','menu bar','tool bar','page tab list','password text','text','combo box','link','list','list box','entry','alert','table','dialog'):
  for v in kids(t):yield from docs(v,z-1)
def doc(w):
 check()
 ds=list(docs(w))
 if not ds:
  ds=[t for k,x in call(w,'GetRelationSet') if int(k)==13 for t in x if role(t) in ('document web','document frame')]
 need(len(ds)==1 and state(ds[0],25),'need one visible dedicated document')
 return ds[0]
def uri(d):
 a=call(d,'GetAttributes',interface='Document')
 return str(a.get('URI') or a.get('DocURL') or '').rstrip('/')
def route(t):
 return str(call(t,'GetURI',dbus.Int32(0),interface='Hyperlink')).rstrip('/')
def editor(url=None):
 w=window()
 d=doc(w)
 s=uri(d)
 need(s==GAME or s.startswith(GAME+'/'),'not in private project')
 if url:need(s==url,'editor route changed')
 return d
def walk(t,p='',lev=26):
 r=role(t)
 if r in ['menu bar','tool bar','page tab list','password text','navigation','banner','content info','menu','footer','internal frame','frame','document frame']:return
 n=name(t).strip()
 if '@' in n or re.search('my account|account menu|signed in|log out|logout|profile menu',n,re.I):return
 yield p,r,n,t
 if lev and r not in ('entry','text','spin button','button','push button','toggle button','combo box','static','static text','password','link','image','check box','list box','radio button'):
  for i,c in enumerate(children(t)):
   if c[0] and not str(c[1]).endswith('/null'):yield from walk(c,p+'.'+str(i),lev-1)
def one(d,r,n):
 hits=[t for _,a,b,t in walk(d) if a==r and b==n]
 need(len(hits)==1,'expected one '+r+' '+n+', got '+str(len(hits)))
 return hits[0]
def action(t):
 return str(call(t,'GetName',dbus.Int32(0),interface='Action')).lower()
def flags(t):
 s=call(t,'GetState')
 return [i for i in range(64) if int(s[i//32])&(1<<(i%32))]
def focus(w,d):
 if state(w,1) or state(d,12) or state(w,12):return True
 if any(state(t,12) for p,r,n,t in walk(component(d)) if r in ('link','entry','button','text','spin button','page tab','combo box','section')):return True
 return False
def show(d,lim=80):
 for i,(p,r,n,t) in enumerate(walk(d)):
  if i>lim:break
  if n or r in ['entry','text','combo box','spin button','button','image']:
   print(p,r,n[:135],text(t)[:110] if r in ['entry','text','combo box','spin button'] else '')
def wait(url,s=13):
 end=time.monotonic()+s
 while time.monotonic()<end:
  check()
  try:
   d=editor(url)
   if any(n=='Hypertext' and r=='link' for _,r,n,t in walk(d)):return d
  except (dbus.DBusException,RuntimeError,IndexError):pass
  time.sleep(.25)
 raise RuntimeError('verify current editor page')
def press(t):
 need(state(t,8) and state(t,25) and action(t) in ('click','press','jump','activate','open','choose','browse','select'),'control inactive or unclear')
 check()
 need(call(t,'DoAction',dbus.Int32(0),interface='Action'),'control did not respond')
def go(d,title,to):
 u=uri(d)
 t=one(component(d),'link',title)
 need(route(t)==to and (to==GAME or to.startswith(GAME+'/')),'link destination mismatch')
 need(title in ('Make','Sell','Back to Game','Untitled Small Stout Tarot Insert','Hypertext - Babel - Alpha','Hypertext - Lots - Alpha','Untitled Poker Folio Set','Add Custom Component'),'unexpected link')
 w=window()
 need(doc(w)==d and uri(d)==u and focus(w,d),'focus required')
 press(t)
 time.sleep(1.1)
 return wait(to)
@contextlib.contextmanager
def live():
 check()
 with firefox():
  check()
  yield
if __name__=='__main__':
 with live():
  w=window()
  d=editor(GAME)
  print('verified',uri(d),'window,document',flags(w),flags(d),'focused',focus(w,d))
  show(d,94)
  for k in ('Sell','Untitled Small Stout Tarot Insert','Add Custom Component'):
   t=one(d,'link',k)
   print(k,route(t) if route(t).startswith(GAME) else 'check alternate route')
def component(d):
 x=at(d,'1')
 need(role(at(x,'3'))=='link' and name(at(x,'3'))=='Hypertext','layout changed')
 return x
def scroll(t):
 if state(t,25):return
 check()
 try:call(t,'ScrollTo',dbus.UInt32(6),interface='Component')
 except dbus.DBusException:pass
 time.sleep(.4)
def focuslink(d,title):
 t=one(component(d),'link',title)
 need(route(t)==GAME or route(t).startswith(GAME+'/'),'unexpected destination')
 need(doc(window())==d and state(d,25),'current window')
 check()
 scroll(t)
 if not state(t,12):
  ok=call(t,'GrabFocus',interface='Component')
  time.sleep(.35)
 scroll(t)
 need(doc(window())==d and state(t,12) and state(t,25),'need visible exact focused link')
 return t
def navigate(d,title,to):
 need(route(one(component(d),'link',title))==to,'route mismatch')
 focuslink(d,title)
 return go(d,title,to)
def scan(d):
 return [(p,r,n,t) for p,r,n,t in walk(component(d)) if p and int(p.split('.')[1])>=3]
def privacy():
 d=editor()
 if uri(d)==GAME:d=navigate(d,'Sell',SELL)
 need(uri(d)==SELL,'not visibility page')
 for i in range(12):
  rows=scan(d)
  if any(r=='button' and n=='Publish' for p,r,n,t in rows):break
  time.sleep(.4)
 states=[(r,n) for _,r,n,t in rows if r in ('static','button','link','heading') and re.search('publish|^private$|^public$|for sale|status',n,re.I)]
 print('privacy',[(r,n[:90]) for r,n in states][:15])
 need(('button','Publish') in states and all(n.lower()!='unpublish' for r,n in states),'check publication state')
 Path('private-chrome-'+str(time.time_ns())+'.txt').write_text(SELL+'\n'+ledger.now()+'\nPublish offered\n')
 return navigate(d,'Make',GAME)
def inventory(d):
 need(uri(d)==GAME,'not game')
 for i in range(18):
  rows=scan(d)
  hits=[(n,route(t)[len(GAME):]) for p,r,n,t in rows if r=='link' and route(t).startswith(GAME+'/') and p.startswith('.6.') and n not in ('Sell','Test','Crowd Sale')]
  if any(n=='Untitled Small Stout Tarot Insert' for n,v in hits):break
  time.sleep(.5)
 out=[n[:190] for p,r,n,t in rows if r in ('static','link','button') and re.search(r'^\$|^no components|using an insert|proof|box|folio|deck|stout|alpha|^hypertext|shipping|order|exclude',n,re.I)]
 print('components',hits,'summary',out[:35])
 need(sum(n=='Untitled Small Stout Tarot Insert' and GAME+v==INSERT for n,v in hits)==1,'component list unavailable')
 Path('inventory-chrome-'+str(time.time_ns())+'.txt').write_text(GAME+'\n'+ledger.now()+'\n'+'\n'.join(out)+'\n')
def browser_controls(w):
 def read(t,z=17):
  r=role(t)
  if r in ('document web','document frame','menu','menu bar','page tab list','page tab','password text','link','list box','dialog','table','alert','list'):return
  if r in ('push button','button','entry','text','combo box','toggle button'):
   n=name(t).strip()
   if n in ('Address and search bar','Location','Address','Reload','Reload this page','Stop','Stop loading this page','Back','Go back','Forward','Back to previous page','Stop loading','Reload page','Reload past this page') or n.startswith(('Reload this page','Back (','Stop loading this page','Go back (','Back,','Stop (','Reload (')):yield r,n,t
   if r!='combo box':return
  if z:
   for c in kids(t):yield from read(c,z-1)
 return list(read(w))
def displayed(w):
 loc=[t for r,n,t in browser_controls(w) if n in ('Address and search bar','Location','Address') and r in ('entry','text','combo box')]
 if len(loc)!=1:return ''
 s=text(loc[0]).strip().rstrip('/')
 for prefix in ('','https://','https://www.'):
  if prefix+s in [GAME,SELL,INSERT]:return prefix+s
 return ''
