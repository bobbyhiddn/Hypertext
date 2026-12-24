from session_ui import locked,firefox,children,role,name,call,dbus,time,urlsplit,ROOT,ORIGIN,Path
import subprocess
PROFILE='/home/cap/.local/share/hypertext-print-chromium/profile'
shortcut=Path('/home/cap/Desktop/Hypertext-Print.desktop')
def active_profile():
 return subprocess.run(['pgrep','-u','cap','-f','^[^ ]*/?chromium[^ ]* .*--user-data-dir='+PROFILE+'( |$)'],stdout=subprocess.PIPE,text=True,check=False).stdout.count('\n')
def check():
 if locked() is not False:raise RuntimeError('locked')
def chrome():
 reg=('org.a11y.atspi.Registry','/org/a11y/atspi/accessible/root')
 for a in children(reg):
  if name(a).lower() not in ['chromium','google chrome','chromium-browser']:continue
  for w in children(a):
   if role(w) not in ('frame','window'):continue
   if ('hypertext' in name(w).lower() or 'game crafter' in name(w).lower()):yield w
def docs(t,depth=18):
 r=role(t)
 if r in ('document web','document frame'):yield t
 elif depth and r not in ('page tab list','list','menu','menu bar','tool bar','entry','text','password text','table','list box','alert','link'):
  for v in children(t):
   try:yield from docs(v,depth-1)
   except dbus.DBusException:continue
def labels(t,depth=20):
 r=role(t)
 if r in ('password text','entry','text','editable text','tool bar','banner','navigation','link','push button','button','heading','label','paragraph','static','static text'):
  if r in ('password text','entry','text','editable text','tool bar','banner','navigation'):return
  n=name(t).strip()
  if n in ('Login','Log In','Sign In','Sign in','Log in','Make','Hypertext','Hypertext - Babel - Alpha','Hypertext - Lots - Alpha','Untitled Small Stout Tarot Insert','Add Custom Component'):yield n
 elif depth and r not in ('menu','menu bar','list box','combo box','password','image','table cell text'):
  for c in children(t):
   try:yield from labels(c,depth-1)
   except dbus.DBusException:continue
def observe():
 check()
 count=0
 for w in chrome():
  print('printer window','Hypertext' in name(w),'Game Crafter' in name(w),'login' in name(w).lower())
  for d in docs(w):
   u=urlsplit(str(call(d,'GetAttributes',interface='Document').get('DocURL','')))
   if u.scheme=='https' and u.netloc=='www.thegamecrafter.com' and u.path.rstrip('/') in (ROOT,'/login'):
    print('page',u.path,sorted(set(labels(d))))
    count+=1
 return count
def start():
 check()
 with firefox() as unused:
  n=active_profile()
  print('dedicated processes',n)
  count=observe()
  if not count and not n and not list(chrome()):
   assert shortcut.is_file() and shortcut.resolve()==shortcut
   line=next(l for l in shortcut.read_text().splitlines() if l.startswith('Exec='))
   assert line=='Exec=chromium --user-data-dir='+PROFILE+' --no-first-run --no-default-browser-check --new-window '+ORIGIN+ROOT, 'check shortcut'
   check()
   subprocess.run(['kioclient','exec',str(shortcut)],timeout=9,check=True)
   print('opened dedicated shortcut')
   time.sleep(5)
   check()
   print('dedicated processes',active_profile())
   count=observe()
  print('verified pages',count)
if __name__=='__main__':start()
