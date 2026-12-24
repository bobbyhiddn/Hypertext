from deck_ui import *
from ledger import HERE,sha,now
def check():
 if locked() is not False:raise RuntimeError('desktop unavailable')
@contextlib.contextmanager
def control():
 check()
 with firefox() as a:
  check()
  yield a
def focused(a,allow_select=False):
 check()
 d,w=activepage(a)
 assert page(d) and 'Hypertext' in name(d)
 assert not list(pickers(a)), 'check existing picker first'
 if not state(d,25) and allow_select:
  # Select the exact game editor only in its own Firefox window.
  ts=[t for t in tabs(w) if name(t).startswith(name(d)) and actions(t)==['switch']]
  if len(ts)==1 and not state(ts[0],23) and state(w,1):
   check()
   assert call(ts[0],'DoAction',dbus.Int32(0),interface='Action')
   time.sleep(.5)
 if not state(w,1) or not state(d,25):
  raise RuntimeError(('editor needs focus',page(d),state(w,1),state(d,25)))
 assert visible(a)[0]==d
 editor(d)
 return d
def home(a):
 d=focused(a,True)
 if page(d)==ROOT+'/sell':
  assert one(d,'button','Publish')
  Path('resumed-private.txt').write_text(ORIGIN+page(d)+'\n'+now()+'\nPublish offered\n')
  go(a,d,'Make',2.6)
 elif page(d)!=ROOT:back(a,d)
 d=focused(a)
 assert page(d)==ROOT
 return d
def goto(a,title,path=None,delay=3):
 d=home(a)
 t=one(d,'link',title)
 assert page(d)==ROOT and focused(a)==d
 activate(t)
 time.sleep(delay)
 d=waitpage(a,path)
 assert focused(a)==d and (not path or page(d)==path)
 return d
def returnto(a,row,force=False):
 if force or ORIGIN+page(focused(a,True))!=row['editor_path']:
  goto(a,row['editor_name'],urlsplit(row['editor_path']).path,5 if row['part'] in ('Words','Lots') else 3)
 d=focused(a)
 assert ORIGIN+page(d)==row['editor_path']
 return d
def insert(a,D):
 row=D['Insert-outside']
 d=returnto(a,row)
 assert text(at(editor(d),'4.1.1.1'))=='1' and text(at(editor(d),'4.1.0.1'))==row['editor_name']
 t=slot(d,'.4.1.2.0',row['dimensions'])
 assert str(call(t,'GetName',dbus.Int32(0),interface='Action'))=='click'
 assert readyfile(row['expected'][7:]) and not row['saved_sha256'] and row['status']=='blank at inventory'
 print('blank verified',page(d),row['expected'])
 assert focused(a)==d
 activate(t)
 time.sleep(1.3)
 check()
 print('chooser count',len(list(pickers(a))))
 if list(pickers(a)):pickerinfo(picker(a))
 else:panels(d)
if __name__=='__main__':
 with control() as a:
  d,w=activepage(a)
  print(page(d),state(w,1),state(d,25),len(list(pickers(a))))
  if list(pickers(a)):pickerinfo(picker(a))
  elif state(w,1):insert(a,current())
def bring(a):
 d,w=activepage(a)
 check()
 if list(pickers(a)):return False
 if not state(w,1):
  titles=[name(t) for t in tabs(w) if state(t,23) and 'Hypertext' in name(t)]
  targets=[t for t in desktop_targets() if role(t)=='push button' and any(name(t).startswith(tt) for tt in titles) and 'Firefox' in name(t) and actions(t)[0].lower()=='press']
  print('Hypertext in foreground of Firefox',bool(titles),'window buttons',len(targets))
  if len(targets)==1 and not state(w,1) and not list(pickers(a)):
   check()
   assert call(targets[0],'DoAction',dbus.Int32(0),interface='Action')
   time.sleep(.8)
 print('active',state(w,1),'target shown',state(d,25))
 return state(w,1)

def choose(a,d,D,key,existing=False):
 row=D[key]
 check()
 assert ORIGIN+page(d)==row['editor_path'] and activepage(a)[0]==d
 p=picker(a)
 assert p[0]==d[0] and state(p,1) and state(p,25) and name(p)=='File Upload' and role(p)=='file chooser'
 rel=row['expected']
 assert rel.startswith('Upload/')
 source=readyfile(rel[7:])
 assert sha(Path(source))==row['digest']
 if row['saved_sha256']:
  assert row['status'] in ('original different pixels','original different dimensions','original same pixels, inspect color profile')
  orig=HERE/row['evidence']
  assert orig.parent==HERE/'original' and orig==orig.resolve() and sha(orig)==row['saved_sha256']
 else:assert row['status'] in ('blank at inventory','blank in editor') and row['part'] not in ('Words','Lots')
 chooser=at(p,'1.0')
 assert role(chooser)=='file chooser' and actions(chooser)==['show_location']
 locpath='.1.0.0.0.1.0.0.0.0.0'
 def location():
  try:
   loc=at(p,locpath)
   if role(loc) in ('text','entry') and state(loc,25) and state(loc,12) and state(loc,8) and 'org.a11y.atspi.EditableText' in call(loc,'GetInterfaces'):return loc
  except IndexError:pass
 if location() is None and not existing:
  assert call(chooser,'DoAction',dbus.Int32(0),interface='Action')
  time.sleep(.35)
 loc=location()
 if not loc:
  pickerinfo(p)
  status(at(p,locpath))
  raise RuntimeError('location missing')
 assert text(loc) in ('',source)
 assert call(loc,'SetTextContents',source,interface='EditableText')
 time.sleep(.5)
 ok=at(p,'.0.1')
 assert name(ok)=='Open' and role(ok)=='button' and actions(ok)==['click'] and state(ok,8) and state(ok,25)
 assert text(loc)==source and state(p,1) and picker(a)==p and ORIGIN+page(d)==row['editor_path']
 check()
 log(key,status='submission pending',file=rel,source=row['editor_path'],previous=row['evidence'])
 row['status']='submission pending'
 activate(ok)
 for i in range(30):
  time.sleep(.18)
  check()
  if not list(pickers(a)):break
 else:raise RuntimeError('check file selection')
 print('sent to editor',key,flush=True)
def evidence(a,d,D,key,widget,phase):
 row=D[key]
 assert ORIGIN+page(d)==row['editor_path'] and (phase=='reopened' or not row['saved_sha256'])
 b=download_button(widget)
 assert focused(a)==d
 with download_event() as done:
  check()
  activate(b)
  f=done()
 assert page(d) and ORIGIN+page(d)==row['editor_path']
 result=capture(D,key,f,row['editor_path'],phase)
 if phase=='reopened' and result not in ('identical file','identical pixels'):
  raise RuntimeError('image mismatch on reopen '+key)
 return result
def insert_check(a,D):
 key='Insert-outside'
 row=D[key]
 d=returnto(a,row,True)
 lines0=record(d,'insert-reopened')
 print(*lines0[11:24],sep='\n')
 assert text(at(editor(d),'4.1.1.1'))=='1' and text(at(editor(d),'4.1.0.1'))==row['editor_name']
 assert sum('image preview' in s for s in lines0)==1
 log(key,proof='approval required',quantity='1')
 return evidence(a,d,D,key,at(editor(d),'4.1.2'),'reopened')
