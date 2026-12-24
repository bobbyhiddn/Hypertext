from foreground import check_front
from image_tab import *
def save_as(x,z=15):
 r=role(x)
 if r=='menu item':
  if name(x).strip().replace('&','').rstrip('.… ').lower()=='save image as' and state(x,25):
   yield x
 elif z and r not in ('document web','document frame','page tab list','menu bar','entry','text','link','table','alert','dialog','list','button'):
  for c in kids(x):
   yield from save_as(c,z-1)
def select_save(row):
 w,d=picture(row)
 buttons=list(save_as(w))
 print('Save image as',len(buttons))
 if len(buttons)!=1:
  print('frame child roles',[(role(t),len(kids(t))) for t in kids(w)])
  return
 b=buttons[0]
 print(action(b),flags(b))
 need(check_front(w,row['dimensions'].replace('x','.*')) and doc(w)==d,'verify opened image')
 press(b)
 time.sleep(.8)
if __name__=='__main__':
 with live():
  select_save(kit()[KEY])
def image_command(row):
 w,d=picture(row)
 out=list(save_as(w))
 def popup(t,depth=6):
  r=role(t)
  if r in ('popup menu','menu'):
   yield from save_as(t)
  elif depth and r in ('window','frame','menu bar','panel','filler','section','grouping','layered pane','unknown','root pane','scroll pane'):
   for c in kids(t):yield from popup(c,depth-1)
 root=(w[0],'/org/a11y/atspi/accessible/root')
 for other in kids(root):
  if other!=w and name(other)=='' and state(other,25):
   out.extend(popup(other))
 print('focused image, exact Save image as',len(out))
 if len(out)!=1:return False
 t=out[0]
 print('command',action(t),flags(t))
 need(check_front(w,row['dimensions'].replace('x','.*')) and doc(w)==d and picture(row)[0]==w,'focus changed')
 if action(t)=='dodefault' and role(t)=='menu item' and state(t,8) and state(t,25):
  check()
  need(call(t,'DoAction',dbus.Int32(0),interface='Action'),'save image action failed')
 else:press(t)
 time.sleep(1)
 return True
def open_image_save(row):
 w,d=picture(row)
 need(check_front(w,row['dimensions'].replace('x','.*'),True) and state(d,12),'check focus')
 im=kids(d)[0]
 index=dbus.Int32(1)
 need(str(call(im,'GetName',index,interface='Action'))=='showContextMenu','check image action')
 check()
 need(call(im,'DoAction',index,interface='Action'),'context action unavailable')
 time.sleep(.48)
 if image_command(row):return True
 def inspect_role(t,z=5):
  r=role(t)
  if r in ('document web','document frame','page tab list','tool bar','entry','list','menu item','table','text','button'):return
  if r in ('menu','popup menu'):
   print('popup present',r,state(t,25))
   return
  if z:
   print('anonymous structure',z,r,len(kids(t)))
   for v in kids(t):inspect_role(v,z-1)
 for x in kids((w[0],'/org/a11y/atspi/accessible/root')):
  if x!=w and not name(x) and state(x,25):inspect_role(x)
 return False
