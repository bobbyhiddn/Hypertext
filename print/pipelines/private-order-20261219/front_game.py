from live_ui import *
import tempfile,dbus.service,dbus.mainloop.glib
from gi.repository import GLib
dbus.mainloop.glib.DBusGMainLoop(set_as_default=True)
def front_game(w,bring=True):
 pattern="Hypertext"
 need(pid(w) in dedicated() and w==window() and editor()==doc(w) and pattern=='Hypertext',"wrong target")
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
 const all = workspace.windowList().filter(function(w){return w.pid == %d && /%s/i.test(String(w.caption)) ;});
 if(all.length!==1){report('matched '+all.length);return;}
 const w=all[0];
 if (w.desktops.length && w.desktops.indexOf(workspace.currentDesktop) < 0){report('different desktop');return;}
 const was=workspace.activeWindow===w;
 if(%s && !was && !w.minimized) workspace.activeWindow=w;
 
 report('Hypertext prior='+was+' current='+(workspace.activeWindow===w)+' minimized='+w.minimized+' display='+w.output.name+' size='+w.frameGeometry.width+'x'+w.frameGeometry.height);
 } catch(err){report('could not query window: '+String(err).substring(0,80));}
})();""" % (client.get_unique_name(),target,pattern,str(bring).lower()))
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
 return any("current=true minimized=false" in x for x in got)

