from printer_dialog import *
from ownership import owned_dialog
def chooser(w,button):
 check()
 s,=kde_dialogs()
 need(owned_dialog(w,s),'expected printer chooser')
 t=at(s,'0.0.1.7.1')
 need(role(t)=='text' and state(t,25) and state(t,12) and state(t,7),'check file field')
 b,=[c for p,r,n,c in controls(s) if r=='push button' and n==button and state(c,25)]
 need(action(b)=='press' and state(b,8),'verify file action')
 return s,t,b
def submit_path(w,button,path,test,callback):
 s,t,b=chooser(w,button)
 need(path.resolve()==path and test(text(t)),'previous choice unexpected')
 check()
 need(call(t,'SetTextContents',str(path),interface='EditableText'),'file name unavailable')
 time.sleep(.5)
 if not kde_dialogs() and button=='Save' and state(s,25) and state(s,21):
  from printer_focus import focus_own_picker
  label=path.name.split('-reopened-')[0].split('-original-')[0]
  row=kit()[label]
  need(path.parent==saved.INBOX and picture(row)[0]==w and focus_own_picker(w,row['dimensions'].replace('x','.*'),s),'printer picker not active')
  time.sleep(.4)
  need(chooser(w,button)==(s,t,b),'file chooser changed')
 need(owned_dialog(w,s) and kde_dialogs()==[s] and text(t)==str(path) and state(t,12) and state(b,8),'verify final selection')
 callback()
 press(b)
 for _ in range(30):
  check()
  time.sleep(.2)
  if not kde_dialogs():return
 raise RuntimeError('check save or open result')
def save_download(D,key,phase):
 r=D[key]
 w,d=picture(r)
 args=(D,key,r['editor_path'],r['editor_name'],r['field'],phase)
 dest=saved.incoming(*args)
 p=dest.with_suffix('.png')
 def pending():
  need(picture(r)==(w,d) and not dest.exists() and not p.exists(),'image changed')
  ledger.log(key,action='saving image',phase=phase,source=r['editor_path'],incoming=str(p.relative_to(ledger.HERE)))
 submit_path(w,'Save',p,lambda v:v.lower().endswith(('.png','.jpg','.jpeg','.webp')),pending)
 for _ in range(45):
  time.sleep(.3)
  if p.is_file() and p.resolve()==p and p.stat().st_size>0:
   size=p.stat().st_size
   time.sleep(.5)
   if p.stat().st_size==size:break
 need(p.is_file() and p.resolve()==p and 0<p.stat().st_size<75000000,'image file pending')
 need(picture(r)==(w,d),'check source after download')
 with dest.open('xb') as f:f.write(p.read_bytes())
 out=saved.record(*args,dest)
 print(key,phase,out)
 if key==KEY and phase=='original':
  old={'digest':ledger.sha(prev(key)),'dimensions':r['dimensions'],'expected':str(prev(key))}
  test=compare(old,dest.read_bytes())
  print('green comparison',test)
  ledger.log(key,prior_edition_comparison=test,prior_edition='towerfall-20261219')
 ledger.export()
 if phase=='reopened':need(out in saved.MATCHES,'saved image differs')
 return out
def back_to_editor(row):
 w,d=picture(row)
 need(check_front(w,row['dimensions'].replace('x','.*'),True) and doc(w)==d and not kde_dialogs(),'check source before Back')
 b,=[t for r,n,t in browser_controls(w) if r=='button' and n=='Back' and state(t,8)]
 press(b)
 time.sleep(1.5)
 return wait(row['editor_path'])
