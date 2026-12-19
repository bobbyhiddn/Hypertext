from print_ui import *
def picture(a,D,key):
 check()
 row=D[key]
 size=row['dimensions'].split('x')
 found=[]
 for app in a:
  for w in children(app):
   if role(w)!='frame' or not state(w,1):continue
   for d in documents(w):
    if state(d,25) and all(q in name(d).lower() for q in size+['png']):
     u=urlsplit(str(call(d,'GetAttributes',interface='Document').get('DocURL','')))
     if u.scheme=='https' and u.netloc in ('s3.amazonaws.com','www.thegamecrafter.com') and len(children(d))==1 and role(at(d,'0'))=='image':
      found.append((w,d))
 assert len(found)==1,('expected current printer image',key,len(found))
 return found[0]
def filemenu(w):
 m=at(w,'21.0.0')
 assert role(m)=='menu' and name(m)=='File' and role(at(w,'21.0'))=='menu bar'
 return m
def menuparts(t,k=4):
 if k:
  for v in children(t):
   if role(v)=='menu item' and name(v).startswith('Save'):yield v
   elif role(v) in ('popup menu','menu','section','panel','filler') and not name(v):yield from menuparts(v,k-1)

def checkimage(a,D,key):
 w,doc=picture(a,D,key)
 u=urlsplit(str(call(doc,'GetAttributes',interface='Document').get('DocURL','')))
 assert u.netloc=='www.thegamecrafter.com' or (u.netloc=='s3.amazonaws.com' and re.search('gamecrafter|tgc',u.path.split('/')[1],re.I))
 return w,doc
def ask_save(a,D,key):
 w,d=checkimage(a,D,key)
 m=filemenu(w)
 if not len(children(m)):activate(m)
 for j in range(20):
  time.sleep(.15)
  check()
  try:
   options=[c for c in children(m) if role(c)=='menu item' and name(c).startswith('Save Page As') and state(c,25)]
   if len(options)==1:break
  except dbus.DBusException:continue
 else:raise RuntimeError('File menu did not offer Save Page As')
 b=options[0]
 assert state(b,8) and state(w,1) and state(d,25)
 print('saving page',key,name(b),actions(b))
 check()
 assert call(b,'DoAction',dbus.Int32(0),interface='Action')
 time.sleep(.6)
 return w,d
def savedialog(a):
 s=[p for app in a for p in children(app) if role(p) in ('file chooser','dialog') and name(p).startswith('Save') and state(p,1) and state(p,25)]
 assert len(s)==1,'no unique Save dialog'
 return s[0]
def testpic(a,D):
 key='Insert-outside'
 if not bring(a):return
 row=D[key]
 d=returnto(a,row)
 assert text(at(editor(d),'4.1.1.1'))=='1'
 print('path',page(d))
 widget=at(editor(d),'4.1.2')
 assert any(r=='image' and n=='preview' for p,r,n,t in walk(widget))
 b=download_button(widget)
 assert focused(a)==d
 activate(b)
 time.sleep(1.9)
 w,pic=ask_save(a,D,key)
 s=savedialog(a)
 print('save dialog',role(s),name(s),s[0]==w[0])
 pickerinfo(s)
def refocus(a):
 d,w=activepage(a)
 track=[d]
 for i in range(22):
  if track[-1]==w:break
  track.append(dbus.Interface(obj(track[-1]),'org.freedesktop.DBus.Properties').Get('org.a11y.atspi.Accessible','Parent',timeout=4))
 linked=[t for t in tabs(w) if name(t).startswith(name(d)) and any(c in track for k,v in call(t,'GetRelationSet') for c in v)]
 print('related',len(linked),'on screen',state(d,25),'active',state(w,1))
 if len(linked)==1 and not state(d,25) and actions(linked[0])==['switch'] and not list(pickers(a)):
  check()
  print('switched',call(linked[0],'DoAction',dbus.Int32(0),interface='Action'))
  time.sleep(1.3)
 if not state(w,1) and state(d,25):bring(a)
 d,w=activepage(a)
 print('editor focus',state(w,1),state(d,25))
 return state(w,1) and state(d,25)
