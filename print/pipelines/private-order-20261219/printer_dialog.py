from picture_save import *
def candidates():
 ids=dedicated()
 for a in kids(REG):
  if not (name(a).lower().startswith(('xdg-desktop-portal','kdialog','kde portal','plasma-integration')) or name(a).lower() in ('chromium','chromium-browser','google chrome') and pid(a) in ids):continue
  for w in kids(a):
   if role(w) in ('dialog','file chooser','window','frame') and state(w,25) and name(w).lower().startswith(('save','open','file upload','choose file','select file')):
    yield w
def controls(t,p='',z=14):
 r=role(t)
 if r in ('table','list','table cell','list item','tree','tree item','tree table','document web','icon','page tab list','menu bar','menu','tool bar','list box','icon view','file','text leaf','image','password text'):return
 if r in ('entry','button','text','push button','toggle button','combo box','file chooser','dialog','frame'):
  n=name(t).rstrip(':').replace('&','')
  if n not in ('Save','Open','Cancel','Name','File name','Location','Save As','Open File','File Upload','File Name','Select','Save File','Save Image','Name of file to save','Filter','Search'):n='-'
  yield p,r,n,t
 if z and r not in ('entry','button','text','push button','toggle button'):
  for i,c in enumerate(kids(t)):yield from controls(c,p+'.'+str(i),z-1)
def inspect_dialog():
 cs=list(candidates())
 print('dialogs',len(cs))
 for w in cs:
  print('type',role(w),flags(w),'save',name(w).startswith('Save'),'picker in Chromium',pid(w) in dedicated())
  for p,r,n,t in controls(w):
   if state(t,25) and (n!='-' or r in ('entry','text','combo box') or state(t,12)):print(p,r,n,flags(t),'editable','org.a11y.atspi.EditableText' in call(t,'GetInterfaces'))
def kde_dialogs():
 return [w for a in kids(REG) if name(a)=='xdg-desktop-portal-kde' for w in kids(a) if role(w)=='dialog' and state(w,1) and state(w,25) and state(w,21)]
def dialog_info():
 wins=kde_dialogs()
 print('active modal dialogs',len(wins))
 for w in wins:
  print('Chromium', 'chromium' in name(w).lower(),'image','image' in name(w).lower(),'relations',[(int(k),len(ts)) for k,ts in call(w,'GetRelationSet')])
  for p,r,n,t in controls(w):
   if state(t,25) and (n!='-' or r in ('entry','text','combo box') or state(t,12)):
    print(p,r,n,flags(t),'editable','org.a11y.atspi.EditableText' in call(t,'GetInterfaces'),'act',action(t) if r in ('push button','button') else '')
