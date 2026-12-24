from desktop import *
from urllib.parse import urlsplit
import json,csv,datetime,re
from pathlib import Path
KIT=Path(os.environ['KIT'])
ROOT='/make/games/9DB4AB6E-E4DA-11F0-8D02-6DECCE0A6439'
ORIGIN='https://www.thegamecrafter.com'
def page(d):
 u=urlsplit(str(call(d,'GetAttributes',interface='Document').get('DocURL','')))
 if u.scheme=='https' and u.netloc=='www.thegamecrafter.com' and (u.path.rstrip('/')==ROOT or u.path.startswith(ROOT+'/')):
  return u.path.rstrip('/')
def target(apps,path=None):
 docs=[d for a in apps for w in children(a) for d in documents(w) if page(d) and (path==None or path==page(d))]
 if len(docs)!=1:raise RuntimeError('matching Hypertext editors '+str(len(docs)))
 return docs[0]
def walk(t,p='',depth=27):
 r=role(t)
 if r in ('menu bar','tool bar','password text','navigation','banner','content info','footer','menu','page tab list'):return
 n=name(t).strip()
 if '@' in n or re.search('my account|account menu|signed in|log out|logout|profile menu',n,re.I):return
 yield p,r,n,t
 if depth and r not in ('document frame','frame','internal frame','image','graphic','password text','entry','text','push button','link','combo box','check box','spin button'):
  for i,c in enumerate(children(t)):yield from walk(c,p+'.'+str(i),depth-1)
def dump(d,lim=240,depth=27):
 print('Target',page(d),name(d))
 for i,(p,r,n,t) in enumerate(walk(d,depth=depth)):
  if i>lim:print('...');break
  if n or r not in ('section','panel','paragraph','grouping','text leaf','static','filler'):print(p,r,n[:165])
if __name__=='__main__':
 with firefox() as apps:
  d=target(apps)
  dump(d)
def text(t):
 try:return str(call(t,'GetText',dbus.Int32(0),dbus.Int32(-1),interface='Text')).replace('\ufffc',' ').strip()
 except dbus.DBusException:return ''
def actions(t):
 try:return [str(a[0]) for a in call(t,'GetActions',interface='Action')]
 except dbus.DBusException:return []
def at(t,p):
 for i in p.strip('.').split('.'):
  if i:t=children(t)[int(i)]
 return t
def editor(d):
 assert page(d)
 e=at(d,'.1.3')
 assert any(name(c)=='Hypertext' and role(c)=='link' for c in children(e))
 return e
def items(d):
 return list(walk(editor(d)))
def lines(d):
 for p,r,n,t in items(d):
  s=text(t) if r in ['entry','text','combo box','spin button','paragraph','section','table cell','heading','list item','static','text leaf','label','alert','description','note'] else ''
  if s==n:s=''
  if n or s or r in ['entry','check box','combo box','spin button','button','link','image','slider']:
   yield ' '.join([p,r,n,s[:380]]).strip()
def record(d,tag):
 assert re.fullmatch('[a-zA-Z0-9_-]+',tag)
 a=[ORIGIN+page(d),datetime.datetime.now().astimezone().isoformat()]+list(lines(d))
 path=Path(tag+'.txt')
 if path.exists():path=Path(tag+'-'+str(time.time_ns())+'.txt')
 path.write_text('\n'.join(a)+'\n')
 return a
def one(d,r,n):
 hits=[t for _,a,b,t in items(d) if (a,b)==(r,n)]
 if len(hits)!=1:raise RuntimeError((r,n,len(hits)))
 return hits[0]
def activate(t):
 a=actions(t)
 assert len(a) and a[0].lower() in ('click','press','jump','activate','open','select','expand','choose','show menu','browse','check','uncheck'),a
 assert call(t,'DoAction',dbus.Int32(0),interface='Action')
def go(apps,d,n,delay=1.6):
 assert n in ('Make','Sell','Hypertext','Hypertext - Babel - Alpha','Hypertext - Lots - Alpha','Untitled Small Stout Tarot Insert','Untitled Poker Folio Set','Add Custom Component')
 t=one(d,'link',n)
 assert page(d)
 activate(t)
 time.sleep(delay)
 return target(apps)
def actions(t):
 try:return [str(call(t,'GetName',dbus.Int32(i),interface='Action')) for i in range(len(call(t,'GetActions',interface='Action')))]
 except dbus.DBusException:return []
def scoped(apps):
 for app in apps:
  for w in children(app):
   for d in documents(w):
    u=urlsplit(str(call(d,'GetAttributes',interface='Document').get('DocURL','')))
    if u.scheme=='https' and u.netloc=='www.thegamecrafter.com' and u.path.startswith('/make/'):
     print(u.path, 'Hypertext?', 'Hypertext' in name(d))
def waitpage(apps,path=None,timeout=12):
 end=time.monotonic()+timeout
 while time.monotonic()<end:
  try:
   d=target(apps,path)
   e=editor(d)
   if len(children(e))>=4:return d
  except (dbus.DBusException,RuntimeError,AssertionError,IndexError):pass
  time.sleep(.45)
 scoped(apps)
 raise RuntimeError('wait for editor')
def go(apps,d,n,delay=1.8):
 assert n in ('Make','Sell','Hypertext','Hypertext - Babel - Alpha','Hypertext - Lots - Alpha','Untitled Small Stout Tarot Insert','Untitled Poker Folio Set','Add Custom Component')
 t=one(d,'link',n)
 assert page(d)
 activate(t)
 time.sleep(delay)
 return waitpage(apps)
def state(t,flag):
 return bool(int(call(t,'GetState')[flag//32]) & (1<<(flag%32)))
def opts(t):
 return [(name(o),state(o,23)) for menu in children(t) for o in children(menu)]
def menuval(t):
 try:
  choices=[n for n,v in opts(t) if v]
  if len(choices)==1:return choices[0]
  return prop(t,'Value')
 except dbus.DBusException:return '?'
def back(apps,d):
 if page(d)==ROOT:return d
 d=go(apps,d,'Hypertext',2.8)
 assert page(d)==ROOT
 return d
def deckread(d,tag):
 a=record(d,tag)
 combos=[t for p,r,n,t in items(d) if r=='combo box']
 from collections import Counter
 print(tag,a[0],next((x for x in a if 'will be printed' in x),'-'))
 print('cards',Counter(x.split('Card ')[-1] for x in a if 'spin button Quantity of this Card' in x),'previews',sum('image preview' in x for x in a),'proofed',sum('button Has been proofed' in x for x in a))
 print('menu',opts(combos[0]),opts(combos[1]) if len(combos)>1 else None)
 vals=[menuval(t) for t in combos]
 print('choices',vals[0],Counter(vals[1:]))
 Path(tag+'-choices.json').write_text(json.dumps(vals))
 print('sample',[x for x in a if 'entry Name' in x][:3],[x for x in a if 'entry Name' in x][-2:])
def back(apps,d):
 if page(d)==ROOT:return d
 t=one(d,'link','Back to Game') if any(r=='link' and n=='Back to Game' for p,r,n,t in items(d)) else one(d,'link','Make')
 assert page(d)
 activate(t)
 time.sleep(2.7)
 return waitpage(apps,ROOT)
def visit(apps,d,title,delay=5):
 d=back(apps,d)
 return go(apps,d,title,delay)
