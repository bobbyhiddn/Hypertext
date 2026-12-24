import dbus,os,time,contextlib
@contextlib.contextmanager
def firefox():
 properties=dbus.Interface(dbus.SessionBus().get_object('org.a11y.Bus','/org/a11y/bus'),'org.freedesktop.DBus.Properties')
 prior=properties.Get('org.a11y.Status','IsEnabled')
 try:
  if not prior: properties.Set('org.a11y.Status','IsEnabled',dbus.Boolean(True,variant_level=1))
  time.sleep(1.3)
  address=dbus.Interface(dbus.SessionBus().get_object('org.a11y.Bus','/org/a11y/bus'),'org.a11y.Bus').GetAddress()
  global b
  b=dbus.bus.BusConnection(str(address))
  root=('org.a11y.atspi.Registry','/org/a11y/atspi/accessible/root')
  yield [a for a in children(root) if 'firefox' in name(a).lower()]
 finally:
  if not prior: properties.Set('org.a11y.Status','IsEnabled',dbus.Boolean(False,variant_level=1))
def obj(t):
 return b.get_object(str(t[0]),str(t[1]),introspect=False)
def call(t,k,*args,interface='Accessible'):
 return getattr(dbus.Interface(obj(t),'org.a11y.atspi.'+interface),k)(*args,timeout=4)
def prop(t,k):
 return str(dbus.Interface(obj(t),'org.freedesktop.DBus.Properties').Get('org.a11y.atspi.Accessible',k,timeout=4))
def children(t): return call(t,'GetChildren')
def name(t):return prop(t,'Name')
def role(t):return str(call(t,'GetRoleName'))

def documents(o,d=26):
 if role(o) in ('document web','document frame'):yield o
 elif d and role(o) not in ('tool bar','menu bar','page tab list','menu','list box'):
  for c in children(o):yield from documents(c,d-1)
if __name__=="__main__":
 with firefox() as apps:
  for app in apps:
   for w in children(app):
    print('Firefox',role(w),len(children(w)))
    for doc in documents(w):
     attrs={str(k):str(v) for k,v in call(doc,'GetAttributes',interface='Document').items()}
     from urllib.parse import urlsplit
     u=urlsplit(attrs.get('DocURL',''))
     if u.hostname in ['thegamecrafter.com','www.thegamecrafter.com']:
      print('Game Crafter',u.path,name(doc)[:85],len(children(doc)))
     else:print('Other or no URL',list(attrs.keys()),'Game Crafter title', 'game crafter' in name(doc).lower())
