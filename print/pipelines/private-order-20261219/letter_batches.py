from batch_ui import *
def route_part(part,allow_new=False):
 need(part in ('Tarot','Letters','Rings'),'unexpected part')
 d=editor()
 d,links=game(d)
 existing=[u for u in links if u.startswith(GAME+'/'+saved.TYPES[part]+'/')]
 need(len(existing)<=1,'duplicate component')
 if existing:
  url=existing[0]
  d=ready_link(d,links[url],url)
  time.sleep(1.4)
  return d
 need(allow_new and not Path('add-'+part+'.json').exists(),'unconfirmed previous request')
 need(links.get(box_url)=='Untitled Small Stout Box' and links.get(INSERT)=='Untitled Small Stout Tarot Insert','check game')
 d=follow_link(d,'Add Custom Component',GAME+'/customizable-components')
 time.sleep(1.35)
 findpart(part)
 add_component(part)
 for _ in range(40):
  time.sleep(.55)
  check()
  try:
   d=editor()
   component_url(d,part)
   if name(at(component(d),'6')).startswith('Untitled'):
    time.sleep(1)
    return d
  except (RuntimeError,IndexError,dbus.DBusException):pass
 raise RuntimeError('verify creation before proceeding')
def inspect_set(d,part):
 print(component_url(d,part),name(at(component(d),'6')))
 display(at(component(d),'7'),130)
 print('types',[(p,r,n[:50],text(t)[:35],flags(t)) for p,r,n,t in walk(at(component(d),'7')) if r in ('combo box','check box','entry','spin button')][:11])
def new_set(part):
 with live():
  d=route_part(part,True)
  inspect_set(d,part)
def form(d,part):
 need(part=='Letters' and component_url(d,part)==GAME+'/MediumCircleChit/1DB7D6C0-FBBD-11F1-9CDB-FE036BEFC63E','check set')
 rt=at(component(d),'7')
 q=one(at(rt,'1'),'spin button','Copies of '+names[part])
 need(text(q)=='1' and name(at(component(d),'6')).strip()=='Untitled '+names[part] and text(one(at(rt,'1'),'entry','Name'))=='Untitled '+names[part],'quantity or title')
 need(Path('add-'+part+'.json').exists(),'set marker')
 return rt
def index_letters(rt):
 items=kids(at(rt,'2'))
 need(name(items[1])=='Medium Circle Chits' and role(items[1])=='heading' and len(items)>=4,'list changed')
 need(any('to create members' in n and '300x300' in n for p,r,n,t in walk(items[-1])),'check drop field')
 out={}
 for m in items[2:-1]:
  h=at(m,'0')
  n=name(h)
  need(role(h)=='heading' and n and n not in out and name(at(m,'3.1'))=='Name' and text(at(m,'3.1'))==n,'letter identity')
  out[n]=m
 return out
def names_in(rt):
 return list(index_letters(rt))
def create_face(d,D,k):
 row=D[k]
 part=row['part']
 need(part in ('Tarot','Letters','Rings') and row['field']=='Face','not a new member face')
 rt=form(d,part)
 before=names_in(rt)
 need(row['status']=='component absent at inventory' and not row['editor_path'] and not row['saved_sha256'],'check member history')
 assigned=[v['editor_name'] for v in D.values() if v['part']==part and v['field']=='Face' and v['editor_path']==uri(d) and v['editor_name']]
 need(sorted(assigned)==sorted(before) and len(before)==len(set(before)),'member mismatch')
 source=ledger.KIT/row['expected']
 need(source==source.resolve() and source.is_relative_to(ledger.KIT/'Upload') and source.suffix=='.png' and ledger.sha(source)==row['digest'],'check PNG')
 need(source.stem not in before,'member exists')
 p,=[p for p,r,n,t in walk(rt) if r=='static' and row['dimensions'] in n and 'to create members' in n]
 t=at(rt,p.rsplit('.',1)[0])
 need(role(t)=='section' and action(t)=='click','upload area')
 f=one(rt,'link','Back to Game')
 anchor(d,f)
 if not state(t,25):
  call(t,'ScrollTo',dbus.UInt32(2),interface='Component')
  time.sleep(.55)
 w=window()
 need(editor(uri(d))==d and state(f,12) and state(t,25) and not kde_dialogs(),'focus')
 press(t)
 for _ in range(24):
  time.sleep(.33)
  check()
  if kde_dialogs():break
 def record():
  need(doc(w)==d and form(d,part)==rt and names_in(rt)==before and ledger.sha(source)==row['digest'] and 'to create members' in name(at(rt,p)),'verify before selection')
  log(D,k,editor_path=uri(d),status='submission pending',file=row['expected'],action='new face')
 submit_path(w,'Open',source,lambda v:v=='',record)
 for i in range(70):
  time.sleep(.7)
  ensure(d)
  rt=form(d,part)
  try:after=names_in(rt)
  except (RuntimeError,dbus.DBusException,IndexError):
   # The drop target disappears temporarily during upload.
   continue
  if len(after)==len(before)+1 and set(before).issubset(after) and len(after)==len(set(after)) and not any(n=='Cancel upload' for p,r,n,t in walk(rt)):
   added,=set(after)-set(before)
   print(k,'new member',added,'count',len(after))
   need(added==source.stem,'check printed name')
   log(D,k,status='preview pending comparison',editor_name=added)
   return
 raise RuntimeError('inspect new member')
def member(d,D,k):
 part=D[k]['part']
 front=k.split('-')[0]+'-face'
 row=D[front]
 rt=form(d,part)
 need(row['editor_path']==uri(d) and row['editor_name']==Path(row['expected']).stem,'check face identity')
 m=index_letters(rt)[row['editor_name']]
 need(text(one(m,'entry','Name'))==row['editor_name'] and text(one(m,'spin button','Quantity of this '+names[part][:-4]))=='1','check quantity or name')
 return m
def options(m):
 t=one(m,'combo box','')
 menu,=kids(t)
 need(role(menu)=='menu' and name(one(m,'static','Back From')).strip()=='Back From','wrong control')
 opts=kids(menu)
 need([name(o) for o in opts]==['Set','Component'] and all(role(c)=='menu item' for c in opts),'unknown back options')
 selected,=[name(o) for o in opts if state(o,23)]
 return selected,t,opts[1]
def field(d,D,k):
 m=member(d,D,k)
 p,=[p for p,r,n,t in walk(m) if n==D[k]['field'] and r=='static']
 return at(m,p.rsplit('.',2)[0])
def use_component(d,D,k):
 part=D[k]['part']
 m=member(d,D,k)
 selected,t,choice=options(m)
 if selected=='Component':return
 need(selected=='Set' and D[k]['status']=='preview pending comparison','prior back')
 need(not any(n=='Back' for p,r,n,g in walk(m)),'already has a back')
 for i in range(3):
  ensure(d)
  s,t,choice=options(member(d,D,k))
  need(s=='Set' and action(t)=='open','verify current choice')
  if state(t,10) and state(choice,25):break
  if state(t,10):
   need(state(t,25) and editor(uri(d))==d,'menu not on page')
   press(t)
   time.sleep(.55)
   s,t,choice=options(member(d,D,k))
   need(s=='Set' and not state(t,10),'check dropdown')
  anchor(d,t)
  ensure(d)
  target=t if i==0 else one(member(d,D,k),'entry','Name')
  call(target,'ScrollTo',dbus.UInt32(2),interface='Component')
  time.sleep(.55)
  need(state(t,12) and state(t,25) and not state(t,10) and options(member(d,D,k))[0]=='Set','menu focus')
  press(t)
  time.sleep(.55)
  ensure(d)
  s,t,choice=options(member(d,D,k))
  if state(t,10) and state(choice,25):break
 need(s=='Set' and state(t,25) and state(choice,25) and action(choice)=='select' and state(t,10) and editor(uri(d))==d,'check menu')
 press(choice)
 time.sleep(1.3)
 need(options(member(d,D,k))[0]=='Component','confirm selection')
 log(D,k,quantity='1',back_from='Component',proof='needs proof')
def pair(d,D,code):
 k=code+'-face'
 j=code+'-back'
 if D[k]['status']=='submission pending':
  row=D[k]
  source=ledger.KIT/row['expected']
  need(row['editor_path']==uri(d) and not row['saved_sha256'] and ledger.sha(source)==row['digest'],'pending face')
  rt=form(d,'Letters')
  items=index_letters(rt)
  other=[v['editor_name'] for v in D.values() if v['part']=='Letters' and v['field']=='Face' and v['editor_name'] and v['slot']!=k]
  need(sorted(other+[source.stem])==sorted(items),'check pending membership')
  m=items[source.stem]
  need(text(at(m,'4.1'))=='1' and options(m)[0]=='Set' and not any(n=='Cancel upload' or r in ('alert','progress bar') for p,r,n,g in walk(rt)),'inspect pending controls')
  p,=[p for p,r,n,g in walk(m) if r=='static' and n=='Face']
  need(slot(d,D,k,at(m,p.rsplit('.',2)[0]),True)[2]=='Needs to be proofed.','inspect uploaded member')
  log(D,k,status='preview pending comparison',editor_name=source.stem,action='found submitted face under its exact name')
  print(k,'reconciled')
 if D[k]['status']=='component absent at inventory':create_face(d,D,k)
 m=member(d,D,k)
 t,b,proof=slot(d,D,k,field(d,D,k),True)
 need(proof=='Needs to be proofed.','inspect new face')
 use_component(d,D,k)
 need(options(member(d,D,k))[0]=='Component','individual back')
 if D[j]['status']=='component absent at inventory':
  node=field(d,D,j)
  need(not any(r=='image' or n=='Download' for p,r,n,t in walk(node)),'back not blank')
  log(D,j,editor_name=D[k]['editor_name'],editor_path=uri(d),quantity='1',back_from='Component',status='blank in editor',proof='not uploaded')
 locate=lambda page,key:field(page,D,key)
 if D[j]['status']=='blank in editor':
  upload(d,D,j,locate(d,j),one(member(d,D,k),'entry','Name'))
 if D[j]['status']=='submission pending':loaded(d,D,j,locate)
 for v in (j,k):
  slot(d,D,v,locate(d,v),True)
  log(D,v,quantity='1',back_from='Component',proof='needs proof')
 print(code,'two previews')
def set_read(d,D,part,codes):
 rt=form(d,part)
 expected=[D[c+'-face']['editor_name'] for c in codes]
 need(sorted(names_in(rt))==sorted(expected) and len(expected)==len(set(expected)),'check set membership')
 totals=[n for p,r,n,t in walk(rt) if r=='static' and ('per set' in n or ' total ' in n)]
 print(part,len(codes),totals)
 need(len(totals)==2 and all(n.startswith(str(len(codes))+' ') for n in totals),'check reopened set totals')
 for code in codes:
  m=member(d,D,code+'-face')
  need(options(m)[0]=='Component','wrong back source')
  for k in (code+'-face',code+'-back'):
   need(slot(d,D,k,field(d,D,k),True)[2]=='Needs to be proofed.','unexpected proof status')
 Path(part+'-read-'+str(time.time_ns())+'.txt').write_text(uri(d)+'\n'+ledger.now()+'\n'+'\n'.join(totals+expected)+'\nIndividual backs for all members, quantity one each. Proofs required.\n')
def verify_set(part,codes,subset=None,restored=False):
 D=kit()
 with live():
  d=editor()
  if uri(d)!=GAME:component_url(d,part)
  if not restored:d=route_part(part)
  else:need(uri(d)==D["H01-face"]["editor_path"],"check restored list")
  set_read(d,D,part,codes)
  def locate(d,k):
   need(options(member(d,D,k))[0]=='Component','unexpected back')
   return field(d,D,k)
  for code in (subset or codes):
   for k in (code+'-face',code+'-back'):
    if D[k]['status']=='preview pending comparison':
     with contextlib.redirect_stdout(io.StringIO()):
      d=acquire(d,D,k,locate,'reopened')
    print(k,D[k]['status'],flush=True)
    need(D[k]['status'] in ('reopened identical pixels','reopened identical file'),'verify member')
  set_read(d,D,part,codes)
  ledger.export()
  d,links=game(d)
  print('final',part,sum('/'+saved.TYPES[part]+'/' in u for u in links))
def stage_set(part,codes):
 D=kit()
 need(part in ['Rings','Letters','Tarot'] and codes and len(set(codes))==len(codes),'check codes')
 with live():
  d=editor()
  if uri(d)==GAME:d=route_part(part,True)
  component_url(d,part)
  try:
   for code in codes:
    need(D[code+'-face']['part']==D[code+'-back']['part']==part,'pair identity')
    pair(d,D,code)
  finally:
   ledger.export()
   print('count',len(names_in(form(d,part))))
   if len(codes)<=2:print('batch',codes)
