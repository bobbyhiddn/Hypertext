from picker import *
def locked():
 try:return bool(dbus.Interface(dbus.SessionBus().get_object('org.freedesktop.ScreenSaver','/ScreenSaver'),'org.freedesktop.ScreenSaver').GetActive())
 except dbus.DBusException:return None
def visible(apps):
 if locked() is not False:raise RuntimeError('Desktop not available')
 d,w=activepage(apps)
 assert len([t for t in tabs(w) if state(t,23)])==1
 return d,w
if __name__=='__main__':
 print('screen lock',locked())
 print('default downloads folder available',Path('/home/cap/Downloads').is_dir())
 if locked() is False:
  with firefox() as apps:
   d,w=visible(apps)
   print('editor',page(d))
   status(w)
   dialoginfo(apps)
