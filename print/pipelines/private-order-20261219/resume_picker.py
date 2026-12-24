from letter_batches import *
from printer_focus import focus_own_picker
def finish_pending(expected):
 D=kit()
 k=expected
 r=D[k]
 ph='reopened'
 with live():
  last=json.loads(ledger.EVENTS.read_text().splitlines()[-1])
  need(last['slot']==k and last['action']=='Download pressed' and last['source']==r['editor_path'] and last['phase']==ph and r['status']=='preview pending comparison','wrong pending image')
  need(not list(saved.INBOX.glob(k+'*')),'check prior save')
  w,d=picture(r)
  z,=[z for a in kids(REG) if name(a)=='xdg-desktop-portal-kde' for z in kids(a) if role(z)=='dialog' and state(z,25) and state(z,21)]
  need(focus_own_picker(w,'300.*300',z),'check parent')
  time.sleep(.5)
  s,t,b=chooser(w,'Save')
  need(s==z and owned_dialog(w,s) and picture(r)==(w,d),'check picker')
  path=Path(text(t))
  need(path.parent==saved.INBOX and re.fullmatch(k+'-'+ph+'-[0-9a-f]{24}[.]png',path.name) and path.resolve()==path and not path.exists() and not path.with_suffix('.image').exists(),'wrong path')
  need(state(t,12) and text(t)==str(path) and state(b,8) and owned_dialog(w,s) and kde_dialogs()==[s],'check active')
  ledger.log(k,action='saving image',phase=ph,source=r['editor_path'],incoming=str(path.relative_to(ledger.HERE)))
  press(b)
  for i in range(45):
   check()
   time.sleep(.3)
   if not kde_dialogs() and path.is_file() and path.stat().st_size>0:break
  time.sleep(.5)
  need(path.is_file() and path.resolve()==path and 0<path.stat().st_size<75000000 and picture(r)==(w,d),'check download')
  dest=path.with_suffix('.image')
  with dest.open('xb') as f:f.write(path.read_bytes())
  answer=saved.record(D,k,r['editor_path'],r['editor_name'],r['field'],ph,dest)
  print('restored',k,answer)
  ledger.export()
  need(answer in saved.MATCHES,'wrong image')
  d=back_to_editor(r)
  time.sleep(1.3)
 
