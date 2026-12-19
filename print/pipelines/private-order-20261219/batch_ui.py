from front_game import front_game
from catalog_ui import *
import sys,io,contextlib
def log(D,k,**kwargs):
 ledger.log(k,**kwargs)
 D[k].update({a:v for a,v in kwargs.items() if a in D[k]})
def ensure(d):
 check()
 need(editor(uri(d))==d and not kde_dialogs(),'editor no longer available')
def anchor(d,t):
 ensure(d)
 scroll(t)
 check()
 call(t,'GrabFocus',interface='Component')
 time.sleep(.38)
 if not state(t,12):
  need(front_game(window()) and editor()==d,'check dedicated window')
  call(t,'ScrollTo',dbus.UInt32(2),interface='Component')
  time.sleep(.3)
  check()
  call(t,'GrabFocus',interface='Component')
  time.sleep(.55)
 # Chrome can focus an off-screen link. Re-align a focused target at the bottom edge.
 for mode in (3,2,6):
  if state(t,25) and state(t,12):break
  ensure(d)
  call(t,'ScrollTo',dbus.UInt32(mode),interface='Component')
  time.sleep(.45)
  if state(t,25) and not state(t,12):
   check()
   call(t,'GrabFocus',interface='Component')
   time.sleep(.35)
 need(state(t,12) and state(t,25) and doc(window())==d,'target not focused')
def follow_link(d,title,url):
 need(url==GAME or url.startswith(GAME+'/'),'outside game')
 candidates=[t for p,r,n,t in walk(component(d)) if r=='link' and n==title and route(t)==url]
 need(len(candidates)==1,'expected one '+title)
 t=candidates[0]
 anchor(d,t)
 need(route(t)==url and name(t).strip()==title,'link changed')
 press(t)
 time.sleep(1)
 if url==GAME+'/customizable-components':
  for _ in range(24):
   try:
    w,d=catalog()
    if len(kids(at(component(d),'12'))):return d
   except (RuntimeError,IndexError,dbus.DBusException):pass
   time.sleep(.4)
  raise RuntimeError('check catalogue')
 d=wait(url,20)
 time.sleep(1.1)
 return d
def game(d):
 if uri(d)!=GAME:
  t=one(component(d),'link','Make')
  need(route(t)==GAME,'game route')
  anchor(d,t)
  press(t)
  time.sleep(1)
  try:d=wait(GAME,12)
  except RuntimeError:
   # Only a focused empty game list after the Make link, never a form.
   w=window()
   panel=doc(w)
   need(displayed(w)==GAME and not uri(panel) and not kids(panel) and not kde_dialogs() and state(panel,12),'inspect Make destination')
   d=blank_list()
 for _ in range(25):
  rows=scan(d)
  if any(r=='link' and n=='Untitled Small Stout Tarot Insert' and route(t)==INSERT for p,r,n,t in rows):break
  time.sleep(.35)
 else:raise RuntimeError('game not loaded')
 links={}
 lines=[]
 for p,r,n,t in rows:
  if r=='link' and n!='preview' and route(t).startswith(GAME+'/') and re.fullmatch('/[A-Za-z]+/[a-fA-F0-9-]{36}',route(t)[len(GAME):]):
   need(route(t) not in links,'duplicate link')
   links[route(t)]=n
  if r in ('static','button','heading','link') and n and not re.search('^preview$',n):lines.append(n)
 f='game-'+str(time.time_ns())+'.txt'
 Path(f).write_text(GAME+'\n'+ledger.now()+'\n'+'\n'.join(lines)+'\n')
 print(f,list(links.values()),[n[:145] for n in lines if re.search(r'^\$|does not|not fit|proof|ship|unable|warning|incompatible|exceed|too big|too large|^issue|must |error',n,re.I)][:18])
 return d,links
def component_url(d,part):
 need(part in names and uri(d).startswith(GAME+'/'+saved.TYPES[part]+'/') and re.fullmatch('[a-fA-F0-9-]{36}',uri(d).split('/')[-1]),'unexpected new part')
 return uri(d)
def reopen(d,part):
 url=component_url(d,part)
 name0=name(at(component(d),'6'))
 d,links=game(d)
 need([s for s in links if s.startswith(GAME+'/'+saved.TYPES[part]+'/')]==[url] and links[url]==name0,'verify one '+part)
 return follow_link(d,name0,url)
def box(d,k):
 u=component_url(d,'Box')
 root=component(d)
 need(name(at(root,'6'))==text(at(root,'7.0.0.1'))=='Untitled Small Stout Box','name')
 q=at(root,'7.0.1.1')
 need(name(q)=='Copies of Small Stout Box' and text(q)=='1','box quantity')
 return at(root,{'Box-top':'7.0.2','Box-bottom':'7.0.3'}[k])
def info(node):
 for p,r,n,t in walk(node):
  print(p,r,n[:110],flags(t),action(t) if r in ('button','section') and 'org.a11y.atspi.Action' in call(t,'GetInterfaces') else '')
def slot(d,D,k,node,filled):
 row=D[k]
 need(uri(d)==row['editor_path'],'component changed')
 rows=list(walk(node))
 need(sum(n==row['field'] and r in ('static','label') for p,r,n,t in rows)==1,'field mismatch '+k)
 prompts=[p for p,r,n,t in rows if r=='static' and row['dimensions'] in n and 'upload' in n]
 need(len(prompts)==1,'wrong size '+k)
 click=at(node,prompts[0].rsplit('.',1)[0])
 need(role(click)=='section' and action(click)=='click','unexpected type')
 images=[t for p,r,n,t in rows if r=='image' and n=='preview']
 get=[t for p,r,n,t in rows if r=='button' and n=='Download']
 needs=[n for p,r,n,t in rows if r=='button' and 'proofed' in n.lower()]
 need(not any(r in ('alert','progress bar') or re.search('cancel upload|failed|error|processing',n,re.I) for p,r,n,t in rows),'upload incomplete')
 need(len(images)==len(get)==len(needs)==int(filled),'unexpected content in '+k)
 return click,(get[0] if filled else None),(needs[0] if filled else '')
def upload(d,D,k,node,focused,blank=True):
 row=D[k]
 u=uri(d)
 args=(D,k,u,row['editor_name'],row['field'])
 source=saved.upload_source(*args,confirmed_blank=blank)
 click,b,proof=slot(d,D,k,node,not blank)
 w=window()
 f=focused if blank else b
 anchor(d,f)
 scroll(click)
 need(slot(d,D,k,node,not blank)[0]==click and state(f,12) and editor(u)==d and state(click,25) and not kde_dialogs(),'check input target')
 press(click)
 for _ in range(24):
  time.sleep(.27)
  check()
  if kde_dialogs():break
 def confirm():
  need(doc(w)==d and uri(d)==u and source==saved.upload_source(*args,confirmed_blank=blank) and slot(d,D,k,node,not blank)[0]==click,'upload changed')
  log(D,k,status='submission pending',previous=row['evidence'],edition='towerfall-blue-20261219',file=row['expected'])
 submit_path(w,'Open',source,lambda v:v=='',confirm)
 print('selected',k,source.name,flush=True)
def loaded(d,D,k,locator,old=''):
 for i in range(120):
  time.sleep(.7)
  ensure(d)
  cur=locator(d,k)
  data=list(walk(cur))
  if any(n=='Cancel upload' or r=='progress bar' for p,r,n,t in data):
   if i==12:print(k,'still uploading')
   continue
  if any(re.search('failed|error|too large|try again',n,re.I) for p,r,n,t in data):
   print([n[:130] for p,r,n,t in data if n])
   raise RuntimeError('check error '+k)
  if any(r=='alert' for p,r,n,t in data):continue
  if any(n=='Cancel upload' or r=='progress bar' for p,r,n,t in data):continue
  if any(n=='Needs to be proofed.' for p,r,n,t in data):
   t,b,proof=slot(d,D,k,cur,True)
   if old and image_src(cur)==old:continue
   time.sleep(.75)
   if slot(d,D,k,locator(d,k),True)[2]==proof:
    log(D,k,status='preview pending comparison',proof='needs proof')
    print(k,'preview shown',flush=True)
    return
 raise RuntimeError('inspect existing submission '+k)
def image_src(node):
 return str(call(one(node,'image','preview'),'GetAttributes').get('src',''))
def blank_list():
 w=window()
 d=doc(w)
 if uri(d)==GAME:return d
 need(displayed(w)==GAME and not uri(d) and not kids(d) and not kde_dialogs(),'verify blank game')
 t,=[t for r,n,t in browser_controls(w) if n=='Reload' and r=='button' and state(t,8)]
 need(state(d,12) and doc(w)==d and displayed(w)==GAME,'check focus')
 press(t)
 time.sleep(2)
 return wait(GAME,20)
def start_box():
 D=kit()
 with live():
  d,links=game(blank_list())
  u,=[u for u,n in links.items() if u.startswith(GAME+'/SmallStoutBox/') and n=='Untitled Small Stout Box']
  need(u.endswith('/75552CCC-FBBB-11F1-BC76-A9F4FA2C9385') and sum('/SmallStoutBox/' in s for s in links)==1,'check box')
  d=follow_link(d,links[u],u)
  for k in ('Box-top','Box-bottom'):
   node=box(d,k)
   if D[k]['status']=='component absent at inventory':log(D,k,editor_name=links[u],editor_path=u,quantity='1',status='blank in editor',proof='not uploaded')
   need(D[k]['status']=='blank in editor','prior event')
   slot(d,D,k,node,False)
  ledger.export()
  for k in ('Box-top','Box-bottom'):
   upload(d,D,k,box(d,k),at(component(d),'7.0.0.1'))
   loaded(d,D,k,box)
  ledger.export()
box_url=GAME+'/SmallStoutBox/75552CCC-FBBB-11F1-BC76-A9F4FA2C9385'
def return_box():
 w=window()
 d=doc(w)
 if uri(d)==box_url:return d
 need(displayed(w)==GAME and not uri(d) and not kids(d) and not kde_dialogs() and state(d,12),'check current page')
 t,=[t for r,n,t in browser_controls(w) if n=='Back' and r=='button' and state(t,8)]
 need(doc(w)==d and displayed(w)==GAME,'verify prior view')
 press(t)
 time.sleep(2.2)
 d=wait(box_url,14)
 box(d,'Box-top')
 return d
def reconcile_box():
 d=return_box()
 display(at(component(d),'7'),40)
 d=follow_link(d,'Make',GAME)
 d,links=game(d)
 need(sum('/SmallStoutBox/' in u for u in links)==1 and links[box_url]=='Untitled Small Stout Box','one box only')
def acquire(d,D,k,locator,phase):
 row=D[k]
 src=row['editor_path']
 saved.location(D,k,uri(d),row['editor_name'],row['field'],phase)
 for attempt in range(6):
  ensure(d)
  saved.location(D,k,uri(d),row['editor_name'],row['field'],phase)
  node=locator(d,k)
  t,b,proof=slot(d,D,k,node,True)
  try:
   anchor(d,b)
  except RuntimeError as exc:
   if str(exc)!='target not focused':raise
   continue
  need(uri(d)==src and doc(window())==d and slot(d,D,k,locator(d,k),True)[1]==b,'target changed')
  if not (state(b,12) and state(b,25) and state(b,8)):
   time.sleep(.4)
   continue
  try:
   press(b)
  except RuntimeError as exc:
   if str(exc)!='control inactive or unclear':raise
   time.sleep(.4)
   continue
  break
 else:raise RuntimeError('Download stayed off screen')
 log(D,k,action='Download pressed',phase=phase,source=src,proof=proof)
 for i in range(50):
  time.sleep(.3)
  check()
  try:
   w,img=picture(row)
   if state(img,12):break
  except (dbus.DBusException,RuntimeError,IndexError):pass
 else:raise RuntimeError('check exact download view for '+k)
 need(not kde_dialogs() and open_image_save(row),'check image save')
 answer=save_download(D,k,phase)
 d=back_to_editor(row)
 for _ in range(25):
  time.sleep(.35)
  check()
  try:
   slot(d,D,k,locator(d,k),True)
   print(k,answer,proof,flush=True)
   return d
  except (IndexError,RuntimeError,dbus.DBusException):pass
 raise RuntimeError('inspect editor after '+k)
def finish_box():
 D=kit()
 with live():
  d=editor(box_url)
  for k in ('Box-top','Box-bottom'):
   s=D[k]['status']
   if s=='blank in editor':
    other=box(d,'Box-top')
    near=one(other,'button','Download') if k=='Box-bottom' else at(component(d),'7.0.0.1')
    upload(d,D,k,box(d,k),near)
   if D[k]['status']=='submission pending':loaded(d,D,k,box)
   slot(d,D,k,box(d,k),True)
  d=reopen(d,'Box')
  for k in ('Box-top','Box-bottom'):
   if D[k]['status']=='preview pending comparison':
    d=acquire(d,D,k,box,'reopened')
   need(D[k]['status'] in ('reopened identical pixels','reopened identical file'),'check match')
  ledger.export()
  print('both box fields matched')
  d,links=game(d)
  need(links[box_url]=='Untitled Small Stout Box' and sum('/SmallStoutBox/' in l for l in links)==1,'box count')
def ready_link(d,n,u):
 need(uri(d)==GAME and u.startswith(GAME+'/'),'verify route')
 for i in range(4):
  ensure(d)
  links=[t for p,r,a,t in walk(component(d)) if r=='link' and n==a and route(t)==u]
  need(len(links)==1,'unique link')
  t=links[0]
  try:
   anchor(d,t)
   if state(t,12) and state(t,25) and route(t)==u and editor(GAME)==d:break
  except (RuntimeError,dbus.DBusException):
   time.sleep(.65)
 else:raise RuntimeError('focus check')
 press(t)
 time.sleep(1.35)
 return wait(u,18)
def verify_box():
 D=kit()
 with live():
  d=editor()
  if uri(d)==GAME:
   d=ready_link(d,'Untitled Small Stout Box',box_url)
   time.sleep(1.5)
  need(uri(d)==box_url,'check route')
  for k in ('Box-top','Box-bottom'):
   slot(d,D,k,box(d,k),True)
   if D[k]['status']=='preview pending comparison':
    d=acquire(d,D,k,box,'reopened')
   need(D[k]['status'] in ('reopened identical pixels','reopened identical file'),'check match')
  ledger.export()
  print('both box fields matched')
  d,links=game(d)
  need(links[box_url]=='Untitled Small Stout Box' and sum('/SmallStoutBox/' in l for l in links)==1,'box count')
