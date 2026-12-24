"""Private physical copies only. Use one existing deck and one placement at a time."""
from alphabet_ui import *
from verify import compare
OK=('reopened identical pixels','reopened identical file')
PROOFS=('Has been proofed.','Needs to be proofed.')
def keys(a):
 need(a in ('L','W'),'unknown deck')
 return [a+'-back']+[a+'%03d'%j for j in range(1,31 if a=='L' else 91)]
def selected(t,options,expected):
 need(role(t)=='combo box','selection changed')
 menu,=kids(t)
 opts=kids(menu)
 need(role(menu)=='menu' and [name(t) for t in opts]==options and all(role(t)=='menu item' for t in opts),'verify menu')
 need([name(t) for t in opts if state(t,23)]==[expected],'verify source')
def header(d,D,a):
 r=D[a+'-back']
 need(uri(d)==r['editor_path'] and uri(d).startswith(GAME+'/PokerDeck/'),'incorrect deck')
 rt=at(component(d),'7')
 title=r['editor_name']
 need(name(at(component(d),'6'))==title and text(at(rt,'1.0.1'))==title,'check deck name')
 total=30 if a=='L' else 90
 need(name(at(rt,'1.3.1'))=='Copies of Poker Deck' and text(at(rt,'1.3.1'))=='1','copies')
 need(name(at(rt,'1.1.0.0.0')).strip()=='Deck Includes','check deck')
 selected(at(rt,'1.1.0.1'),['All Cards','Random Cards','Random Cards (no duplicates)'],'All Cards')
 need(name(at(rt,'1.1.1.1')).strip()==str(total) and name(at(rt,'1.3.2.0')).strip()==str(total)+' cards per deck' and name(at(rt,'1.3.3.0')).strip()==str(total)+' total cards','still loading deck')
 need(len(kids(at(rt,'2')))==total+3 and name(at(rt,'2.1')).strip()=='Cards','number of rows')
 return rt
def full(d,D,a):
 for j in range(53):
  try:return header(d,D,a)
  except (RuntimeError,IndexError,dbus.DBusException):
   check()
   time.sleep(.35)
 return header(d,D,a)
def position(rt,D,k):
 r=D[k]
 need(r['dimensions']=='825x1125' and r['back_from']=='Deck' and r['quantity']=='1','check card settings')
 if k.endswith('-back'):
  need(r['field']=='Back','wrong back')
  return at(rt,'1.2')
 n=int(k[1:])
 m=at(rt,'2.'+str(n+1))
 nm=('lot_' if k[0]=='L' else 'card_')+k[1:]
 need(r['field']=='Face' and name(at(m,'0')).strip()==r['editor_name']==nm and text(at(m,'3.1'))==nm,'check card name')
 need(name(at(m,'4.1')).strip()=='Quantity of this Card' and text(at(m,'4.1'))=='1','card count')
 need(name(at(m,'5.0.0.0')).strip()=='Back From','wrong control')
 selected(at(m,'5.0.1'),['Deck','Card'],'Deck')
 return at(m,'6')
def scan_deck(d,D,a):
 rt=full(d,D,a)
 lines=[]
 for k in keys(a):
  check()
  row=position(rt,D,k)
  proof=slot(d,D,k,row,True)[2]
  need(proof in PROOFS,'unknown proof state')
  lines.append(k+' '+D[k]['editor_name']+' | '+proof)
 need(len(set(lines))==len(keys(a)) and editor(D[a+'-back']['editor_path'])==d,'verify deck')
 f=Path(a+'-deck-'+str(time.time_ns())+'.txt')
 f.write_text(uri(d)+'\n'+ledger.now()+'\nOne deck, All Cards. Each card quantity one and Back From Deck.\n'+'\n'.join(lines)+'\n')
 print(f,len(lines),'images',sum('Has been proofed.' in s for s in lines),'already proofed')
def to_deck(d,D,a):
 d,links=game(d)
 checklist(links)
 need(len(links)==9 and len([v for v in links if '/PokerDeck/' in v])==2,'check project count')
 for k in ('L-back','W-back'):
  need(links.get(D[k]['editor_path'])==D[k]['editor_name'],'unexpected deck')
 u=D[a+'-back']['editor_path']
 time.sleep(.7)
 return ready_link(d,links[u],u)
def locator(D,a):
 def locate(d,k):
  need(k in keys(a),'wrong card')
  return position(full(d,D,a),D,k)
 return locate
def validate_evidence(D,k):
 row=D[k]
 p=ledger.HERE/row['evidence']
 need(p.resolve()==p and p.parent in (ledger.HERE/'original',ledger.HERE/'reopened') and p.name.startswith(k+'-') and ledger.sha(p)==row['saved_sha256'],'backup missing or changed')
 return compare(row,p.read_bytes())
def keep(D,k):
 r=D[k]
 result=validate_evidence(D,k)
 need(result in saved.MATCHES and r['status']=='original '+result,'check original')
 log(D,k,status='reopened '+result,action='original matched in reopened deck, left in place')
def originals(a,seconds=225):
 D=kit()
 limit=time.monotonic()+seconds
 with live():
  d=editor()
  if uri(d)!=D[a+'-back']['editor_path']:
   need(uri(d)==GAME or uri(d)==D[('L' if a=='W' else 'W')+'-back']['editor_path'],'check current editor')
   d=to_deck(d,D,a)
  scan_deck(d,D,a)
  locate=locator(D,a)
  try:
   for k in keys(a):
    if time.monotonic()>=limit:break
    r=D[k]
    if r['status']=='existing art unverified':
     proof=slot(d,D,k,locate(d,k),True)[2]
     with contextlib.redirect_stdout(io.StringIO()):
      d=acquire(d,D,k,locate,'original')
     print(k,r['status'],proof,flush=True)
    if r['status'] in ('original identical file','original identical pixels'):keep(D,k)
    if r['status'].startswith('original ') or r['status'] in OK:validate_evidence(D,k)
    else:need(False,'inspect prior activity')
   print('deck',a,ledger.Counter(D[k]['status'] for k in keys(a)))
  finally:ledger.export()
DIFFERENT=('original different pixels','original different dimensions','original same pixels, inspect color profile')
def refresh_cards(a,batch=15,seconds=242):
 D=kit()
 limit=time.monotonic()+seconds
 need(0<batch<=20,'batch size')
 for k in keys(a):
  r=D[k]
  need((r['status'] in DIFFERENT+OK or r['status'] in ('preview pending comparison','submission pending')) and r['saved_sha256'],'capture all originals first')
  if r['status'] in OK:need(validate_evidence(D,k) in saved.MATCHES,'check prior match')
  elif r['status'] in DIFFERENT:need('original '+validate_evidence(D,k)==r['status'],'check original comparison')
  else:need(validate_evidence(D,k) not in saved.MATCHES,'original missing')
 locate=locator(D,a)
 with live():
  d=editor()
  if uri(d)==GAME:d=to_deck(d,D,a)
  need(uri(d)==D[a+'-back']['editor_path'] and not kde_dialogs(),'check deck')
  scan_deck(d,D,a)
  pending=[k for k in keys(a) if D[k]['status'] in ('preview pending comparison','submission pending')]
  additions=[] if pending else [k for k in keys(a) if D[k]['status'] in DIFFERENT][:batch]
  try:
   for k in additions:
    if time.monotonic()>=limit-10-8.7*len(pending):break
    need(k not in pending and D[k]['status'] in DIFFERENT,'no repeat')
    cur=locate(d,k)
    proof=slot(d,D,k,cur,True)[2]
    need(proof=='Has been proofed.','check unexpected unproofed artwork')
    # Preserve the prior image, proof state and source field with every submission.
    need('original '+validate_evidence(D,k)==D[k]['status'],'backup different')
    prior=image_src(cur)
    log(D,k,action='backed up before change',previous=D[k]['evidence'],previous_proof=proof)
    upload(d,D,k,cur,None,blank=False)
    loaded(d,D,k,locate,old=prior)
    pending.append(k)
   ledger.export()
   if not pending:return
   d=to_deck(d,D,a)
   scan_deck(d,D,a)
   for k in pending:
    if time.monotonic()>=limit:break
    need(slot(d,D,k,locate(d,k),True)[2]=='Needs to be proofed.','check pending artwork')
    need(D[k]['status'] in ('preview pending comparison','submission pending'),'check upload')
    with contextlib.redirect_stdout(io.StringIO()):
     d=acquire(d,D,k,locate,'reopened')
    need(D[k]['status'] in OK and validate_evidence(D,k) in saved.MATCHES,'saved comparison')
    log(D,k,proof='Needs to be proofed.',quantity='1',back_from='Deck')
    print(k,D[k]['status'])
   scan_deck(d,D,a)
   print('FINAL',a,ledger.Counter(D[k]['status'] for k in keys(a)))
  finally:ledger.export()
