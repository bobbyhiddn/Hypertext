from batch_ui import *
HURL=GAME+'/MediumCircleChit/1DB7D6C0-FBBD-11F1-9CDB-FE036BEFC63E'
GFILE=Path('Greek-set.json')
marker=Path('add-Greek.json')
titles={'H':'Hebrew Letters','G':'Greek Letters'}
blank_title='Untitled Medium Circle Chit Set'
def alphabet(letter):
 need(letter in titles,'unexpected letter group')
 codes=[r[0] for r in ledger.rows('Letters.csv') if r[0].startswith(letter)]
 need(codes==[letter+'%02d'%i for i in range(1,23 if letter=='H' else 25)],'wrong code list')
 return codes
def known():
 out={'H':HURL}
 if GFILE.exists():
  entry=json.loads(GFILE.read_text())
  need(marker.exists() and entry[0]==GAME and entry[1]!=HURL and re.fullmatch(re.escape(GAME)+'/MediumCircleChit/[A-Fa-f0-9-]{36}',entry[1]),'invalid Greek set')
  out['G']=entry[1]
 return out
def identify(d):
 u=component_url(d,'Letters')
 match,=[a for a,v in known().items() if v==u]
 return match
def checklist(links,blank=False):
 found={u:n for u,n in links.items() if u.startswith(GAME+'/MediumCircleChit/')}
 ids=known()
 need(set(found)==set(ids.values()),'check all letter sets before proceeding')
 for a,u in ids.items():
  need(found[u] in (titles[a],blank_title),'check alphabet title')
 need(links.get(INSERT)=='Untitled Small Stout Tarot Insert' and links.get(box_url)=='Untitled Small Stout Box' and sum('/BullseyeChit/' in v for v in links)==1,'check game')
def select_group(d,a,blank=False):
 d,links=game(d)
 checklist(links,a if blank else False)
 u=known()[a]
 d=ready_link(d,links[u],u)
 time.sleep(1.3)
 need(identify(d)==a,'wrong group')
 return d
def form(d,part,allow_blank=False):
 a=identify(d)
 rt=at(component(d),'7')
 q=one(at(rt,'1'),'spin button','Copies of Medium Circle Chit Set')
 title=name(at(component(d),'6')).strip()
 need(part=='Letters' and text(q)=='1' and text(one(at(rt,'1'),'entry','Name'))==title and title in (titles[a],blank_title),'check group name and copies')
 return rt
def index_letters(rt):
 items=kids(at(rt,'2'))
 need(name(items[1])=='Medium Circle Chits' and role(items[1])=='heading' and len(items)>=3,'list changed')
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
 need(k.split('-')[0] in alphabet(identify(d)),'letter group')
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
 need(code in alphabet(identify(d)),'wrong alphabet')
 k=code+'-face'
 j=code+'-back'
 if D[k]['status']=='submission pending':
  row=D[k]
  source=ledger.KIT/row['expected']
  need(row['editor_path']==uri(d) and not row['saved_sha256'] and ledger.sha(source)==row['digest'],'pending face')
  rt=form(d,'Letters')
  items=index_letters(rt)
  other=[v['editor_name'] for v in D.values() if v['part']=='Letters' and v['editor_path']==uri(d) and v['field']=='Face' and v['editor_name'] and v['slot']!=k]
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
 need(codes==alphabet(identify(d))[:len(codes)],'wrong alphabet membership')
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
 Path(titles[identify(d)].split()[0]+'-read-'+str(time.time_ns())+'.txt').write_text(uri(d)+'\n'+ledger.now()+'\n'+'\n'.join(totals+expected)+'\nIndividual backs for all members, quantity one each. Proofs required.\n')
def work_group(a,limit,verify_only=False,restored=False):
 D=kit()
 codes=alphabet(a)[:limit]
 need(len(codes)==limit and 0<limit<=len(alphabet(a)),'limit')
 def confirmed(c):return all(D[c+'-'+s]['status'] in ('reopened identical file','reopened identical pixels') for s in ('face','back'))
 def locate(d,k):
  need(identify(d)==a and options(member(d,D,k))[0]=='Component','check individual back')
  return field(d,D,k)
 with live():
  d=editor()
  if uri(d)==GAME:
   d=select_group(d,a)
   restored=True
  need(identify(d)==a,'verify alphabet')
  rt=form(d,'Letters')
  observed=names_in(rt)
  expected=[Path(D[c+'-face']['expected']).stem for c in codes]
  need(set(observed)==set(expected[:len(observed)]) and len(observed)<=limit,'check current codes, counts, alphabet')
  need(all(v['slot'].split('-')[0] in codes for v in D.values() if v['editor_path']==uri(d)),'mismatching ledger')
  try:
   if not verify_only:
    for c in codes:
     if confirmed(c):continue
     if all(D[c+'-'+side]['status']=='preview pending comparison' for side in ('face','back')):
      need(options(member(d,D,c+'-face'))[0]=='Component','check previously uploaded pair')
      continue
     pair(d,D,c)
     restored=False
    ledger.export()
   if not restored:d=select_group(d,a)
   set_read(d,D,'Letters',codes)
   for c in codes:
    if confirmed(c):continue
    for k in (c+'-face',c+'-back'):
     if D[k]['status']=='preview pending comparison':
      with contextlib.redirect_stdout(io.StringIO()):
       d=acquire(d,D,k,locate,'reopened')
     need(D[k]['status'] in ('reopened identical pixels','reopened identical file'),'inspect '+k)
     print(k,D[k]['status'],flush=True)
   set_read(d,D,'Letters',codes)
   print('COMPARED',titles[a],len(codes),uri(d))
   d,links=game(d)
   checklist(links)
   print('saved groups',[(v,links[u])for v,u in known().items()])
  finally:ledger.export()
def greek_baseline():
 D=kit()
 need(not GFILE.exists() and not marker.exists(),'inspect prior Greek request')
 need(all(D[c+'-'+side]['status'].startswith('reopened identical') and D[c+'-'+side]['editor_path']==HURL and D[c+'-'+side]['quantity']=='1' and D[c+'-'+side]['back_from']=='Component' for c in alphabet('H') for side in ('face','back')),'incomplete Hebrew set')
 need(all(D[c+'-'+side]['status']=='component absent at inventory' and not D[c+'-'+side]['editor_path'] for c in alphabet('G') for side in ('face','back')),'existing Greek data')
def save_greek_route(d):
 need(marker.exists() and not GFILE.exists(),'check prior creation')
 u=component_url(d,'Letters')
 need(u!=HURL and name(at(component(d),'6'))==blank_title and not kde_dialogs(),'check new group')
 rt=at(component(d),'7')
 need(text(one(rt,'spin button','Copies of Medium Circle Chit Set'))=='1' and [text(t) for p,r,n,t in walk(rt) if r=='entry' and n=='Name']==[blank_title],'check new quantity and members')
 need(any('to create members' in n and '300x300' in n for p,r,n,t in walk(rt)),'check empty set')
 with GFILE.open('x') as f:json.dump([GAME,u,'Greek Letters',ledger.now()],f)
 print('confirmed empty Greek component',u)
def request_greek():
 greek_baseline()
 with live():
  d,links=game(editor(GAME))
  checklist(links)
  need(len(links)==8 and set(known())=={'H'} and not kde_dialogs(),'verify component list')
  d=select_group(d,'H')
  set_read(d,kit(),'Letters',alphabet('H'))
  d,again=game(d)
  need(links==again,'component list changed')
  checklist(again)
  follow_link(d,'Add Custom Component',GAME+'/customizable-components')
  time.sleep(1.4)
  card=findpart('Letters')
  w,d=catalog()
  b=one(card,'button','Add to Game')
  scroll(b)
  check()
  call(b,'GrabFocus',interface='Component')
  time.sleep(.5)
  greek_baseline()
  need(catalog()==(w,d) and result('Letters')==card and state(b,12) and state(b,25) and not kde_dialogs(),'confirm target')
  with marker.open('x') as f:json.dump([ledger.now(),GAME,HURL,'Add one Greek Medium Circle Chit Set'],f)
  press(b)
  for i in range(40):
   time.sleep(.6)
   check()
   try:
    u=component_url(editor(),'Letters')
    if u!=HURL and name(at(component(editor(u)),'6'))==blank_title:break
   except (RuntimeError,IndexError,dbus.DBusException):pass
  time.sleep(1.5)
  save_greek_route(editor())
  d=select_group(editor(),'G')
  rt=form(d,'Letters')
  need(not names_in(rt),'check Greek set after reopening')
