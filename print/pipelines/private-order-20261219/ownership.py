from live_ui import *
import tempfile,dbus.service,dbus.mainloop.glib
from gi.repository import GLib
dbus.mainloop.glib.DBusGMainLoop(set_as_default=True)
def owned_dialog(w,dialog):
 pattern="3525.*4725"
 bring=False
 need(pid(w) in dedicated() and re.fullmatch(r'[0-9]+[.][*][0-9]+',pattern),"wrong target")
 target=int(pid(w))
 check()
 client=dbus.SessionBus(private=True)
 loop=GLib.MainLoop()
 got=[]
 class Receiver(dbus.service.Object):
  @dbus.service.method('org.hypertext.View',in_signature='s',out_signature='')
  def Result(self,info):
   got.append(str(info))
   loop.quit()
 obj=Receiver(client,'/Hypertext')
 with tempfile.TemporaryDirectory(dir='.') as td:
  s=Path(td,'show.js').resolve()
  s.write_text("""(function() {
 const report=function(value){ callDBus('%s','/Hypertext','org.hypertext.View','Result',value); };
 try {
 const a=workspace.activeWindow;
 if(!a || a.pid!=%d){report('not active');return;}
 let x=a;
 for(let n=0;n<6 && x;n++){
  if(x.pid==%d){report('printer parent');return;}
  x=x.transientFor;
 }
 report('parent unavailable');
 } catch(err){report('could not query window: '+String(err).substring(0,80));}
})();""" % (client.get_unique_name(),int(pid(dialog)),target))
  mgr=dbus.Interface(client.get_object('org.kde.KWin','/Scripting',introspect=False),'org.kde.kwin.Scripting')
  tag='hypertext-focus-check-'+str(time.time_ns())
  i=int(mgr.loadScript(str(s),tag,signature='ss'))
  need(i>=0,'KWin activation unavailable')
  try:
   check()
   dbus.Interface(client.get_object('org.kde.KWin','/Scripting/Script'+str(i)),'org.kde.kwin.Script').run(timeout=4)
   GLib.timeout_add(2000,lambda: (loop.quit(), False)[1])
   loop.run()
  finally: mgr.unloadScript(tag)
 print('compositor',got)
 obj.remove_from_connection()
 client.close()
 return any("printer parent" in x for x in got)

