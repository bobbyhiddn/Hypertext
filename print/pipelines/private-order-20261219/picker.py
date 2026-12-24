from stage import *
import desktop
import hashlib
def files():
 manifest=list(csv.reader((KIT/'Inventory.csv').open(encoding='utf-8-sig')))[1:]
 f={r[i]:r[i+3] for r in manifest for i in (4,5) if r[i]}
 assert len(f)==222
 return f
def readyfile(rel):
 p=KIT/('Upload/'+rel)
 assert p.resolve()==p and p.is_relative_to(KIT/'Upload') and p.suffix=='.png'
 assert hashlib.sha256(p.read_bytes()).hexdigest()==files()['Upload/'+rel]
 return str(p)
def pickers(apps):
 root=('org.a11y.atspi.Registry','/org/a11y/atspi/accessible/root')
 for a in children(root):
  if a in apps or 'xdg-desktop-portal' in name(a).lower():
   for w in children(a):
    if role(w) in ('file chooser','dialog','file selection dialog') and name(w) in ('File Upload','Open File','Open','Choose File','Open Files','Select File','Choose Files','Select Files','Upload File'):
     yield w
def picker(apps):
 w=list(pickers(apps))
 assert len(w)==1, len(w)
 return w[0]
def pickerinfo(w,p='',depth=14):
 r=role(w)
 if r in ['table','tree table','tree','table cell','list','list box','list item','file','document web','icon view','icon','tree item','page tab list','menu','combo box','menu bar']:return
 if r in ('push button','button','toggle button','entry','text','file chooser','dialog','check box','radio button'):
  n=name(w)
  label=n if n in ('File Upload','Open','_Open','Select','Cancel','Location','Location:','Name','Name:','Enter Location','Type a file name','Search','File name','File name:','Open File','Show Location Entry','Show location entry') else '...'
  print(p,r,label,actions(w))
 if depth:
  for j,c in enumerate(children(w)):pickerinfo(c,p+'.'+str(j),depth-1)
def slot(d,path,dims):
 t=at(editor(d),path)
 assert actions(t)==['click'] and role(t)=='section'
 assert any(('Drag or click here to upload' in text(c) and dims in text(c)) for c in children(t))
 parent=at(editor(d),path.rsplit('.',1)[0])
 assert not any(r=='image' or (r=='button' and n=='Download') for p,r,n,c in walk(parent))
 return t
def panels(d):
 assert page(d)
 for i,c in enumerate(children(d)):
  if i<3:continue
  print(i,role(c),len(children(c)))
  for j,(p,r,n,t) in enumerate(walk(c,'.'+str(i),9)):
   if j>80:break
   if r in ('dialog','entry','button','link','file chooser','heading','list item','tab','page tab','alert','label','document web') or actions(t):
    if re.search(r'upload|browse|computer|image|file|close|cancel|select|folder|choose|drop|drag|desktop|device|open|local|library|manager|new',n,re.I) or not n:print(p,r,n[:72],actions(t))
   elif r in ('section','paragraph','text leaf') and re.search('upload|choose|click|select|library',text(t),re.I):print(p,r,text(t)[:90])
def tabs(t,depth=12):
 r=role(t)
 if r=='page tab':
  if 'Hypertext' in name(t):yield t
 elif depth and r not in ('document web','document frame','tool tip','menu bar','menu','list box','combo box','entry','list item','password text'):
  for c in children(t):yield from tabs(c,depth-1)
def status(t):
 try:bounds=tuple(map(int,call(t,'GetExtents',dbus.UInt32(1),interface='Component')))
 except dbus.DBusException:bounds=None
 print(role(t),[k for k,i in [('active',1),('enabled',8),('focusable',11),('focused',12),('selected',23),('sensitive',24),('showing',25),('visible',30)] if state(t,i)],bounds,actions(t))
def activepage(apps):
 d=target(apps)
 windows=[w for a in apps for w in children(a) if d in list(documents(w))]
 assert len(windows)==1
 w=windows[0]
 return d,w
def dialoginfo(apps):
 root=('org.a11y.atspi.Registry','/org/a11y/atspi/accessible/root')
 for a in children(root):
  if a in apps or 'portal' in name(a).lower():
   for w in children(a):
    print('window',name(a),role(w),state(w,1),state(w,25),len(children(w)))
    if role(w) in ('dialog','file chooser') or w in list(pickers(apps)):pickerinfo(w)
 d,w=activepage(apps)
 status(d)
 print('additional panels',[(i,role(c),len(children(c))) for i,c in enumerate(children(d)) if i>3])
def taskbuttons(t,k=15):
 r=role(t)
 if r in ('document web','password text','menu bar','menu','tool tip','notification','alert','entry','text','table','table cell','paragraph','window','dialog','tree','list box'):return
 if r in ('push button','button','toggle button','list item','page tab','icon','check box','panel','filler','tool bar','grouping','application','frame','desktop frame','list','unknown'):
  n=name(t)
  if re.search(r'(^Firefox$|^Mozilla Firefox$|^Hypertext.*Firefox|^File Upload|^Open File|^Choose File|^Select Files)',n,re.I):
   yield t
 if k:
  for v in children(t):yield from taskbuttons(v,k-1)
def taskcheck():
 for a in children(('org.a11y.atspi.Registry','/org/a11y/atspi/accessible/root')):
  if name(a)=='plasmashell':list(taskbuttons(a))
def desktop_targets():
 for a in children(('org.a11y.atspi.Registry','/org/a11y/atspi/accessible/root')):
  if name(a)=='plasmashell':yield from taskbuttons(a)
