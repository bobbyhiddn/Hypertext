from alphabet_ui import *
def finish_image(k,phase='reopened'):
 D=kit()
 row=D[k]
 ev=list(map(json.loads,ledger.EVENTS.read_text().splitlines()[-2:]))
 need([e.get('action') for e in ev]==['Download pressed','saving image'] and all(e['slot']==k and e.get('source')==row['editor_path'] and e.get('phase')==phase for e in ev),'check latest download')
 u=row['editor_path']
 p=ledger.HERE/ev[-1]['incoming']
 need(p.parent==saved.INBOX and re.fullmatch(re.escape(k+'-'+phase)+'-[0-9a-f]{24}[.]png',p.name) and p.resolve()==p,'receipt')
 dest=p.with_suffix('.image')
 with live():
  w,d=picture(row)
  need(not kde_dialogs() and p.is_file() and 0<p.stat().st_size<75000000 and state(d,12),'check download')
  blob=p.read_bytes()
  time.sleep(.65)
  need(p.read_bytes()==blob and picture(row)==(w,d),'file changed')
  if not dest.exists():
   with dest.open('xb') as f:f.write(blob)
  need(dest.resolve()==dest and dest.read_bytes()==blob,'unexpected file')
  answer=saved.record(D,k,u,row['editor_name'],row['field'],phase,dest)
  print('recovered',k,answer)
  ledger.export()
  if phase=='reopened':need(answer in saved.MATCHES,'image mismatch')
  d=back_to_editor(row)
  time.sleep(1.35)
  need(editor(u)==d,'unexpected editor')
