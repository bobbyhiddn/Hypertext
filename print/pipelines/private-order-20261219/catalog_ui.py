from staged_picker import *
def catalog():
 ids=dedicated()
 found=[w for a in kids(REG) if name(a).lower()=='chromium' and pid(a) in ids for w in kids(a) if role(w)=='frame' and state(w,25) and 'Add Customizable Components' in name(w)]
 need(len(found)==1,'catalogue windows')
 w,=found
 d=doc(w)
 need(uri(d).split('?')[0]==GAME+'/customizable-components','game')
 need(route(at(component(d),'2.0.1.1'))==GAME,'breadcrumb')
 return w,d
def display(t,level=120):
 for i,(p,r,n,g) in enumerate(walk(t)):
  if i>=level:break
  if n or r in ('text','spin button','entry','combo box','button'):
   print(p,r,n[:105], text(g)[:75] if r in ('text','spin button','entry','combo box') else '')
names={'Box':'Small Stout Box','Tarot':'Tarot Folio Set','Letters':'Medium Circle Chit Set','Rings':'Bullseye Chit Set'}
def find_product(part):
 w,d=catalog()
 entry=one(at(component(d),'8'),'entry','Search')
 need(text(entry) in (names[part],''),'search in use')
 if text(entry)!=names[part]:
  scroll(entry)
  check()
  call(entry,'GrabFocus',interface='Component')
  time.sleep(.25)
  need(state(entry,12) and state(entry,25) and catalog()==(w,d),'search field')
  check()
  need(call(entry,'SetTextContents',names[part],interface='EditableText'),'catalogue search')
  time.sleep(2)
 w,d=catalog()
 base=at(component(d),'12')
 print('results',[(p,n,urlsplit(route(t)).path if route(t).startswith(ORIGIN+'/make/products/') else 'other') for p,r,n,t in walk(base) if r=='link' and n==names[part]])
 display(base,65)
def details(part):
 w,d=catalog()
 entry=one(at(component(d),'8'),'entry','Search')
 print('search term',text(entry) in ('',names[part]),call(entry,'GetInterfaces'))
 root=at(component(d),'12')
 rows=list(walk(root))
 print('choices',[(p,n) for p,r,n,t in rows if r=='link' and p.endswith('.0.0')][:55])
 for p,r,n,t in rows[-20:]:
  if r in ('link','button','static'):print(p,r,n[:72],route(t).startswith(GAME+'/customizable-components?') if r=='link' else '')
def section(section):
 w,d=catalog()
 category,=[t for p,r,n,t in walk(at(component(d),'11')) if r=='link' and re.fullmatch(re.escape(section)+' [0-9]+',n)]
 dest=route(category)
 need(dest.startswith(GAME+'/customizable-components?') and dest.endswith('='+section) and section in ('Packaging','Books','Punchouts'),'category')
 follow(category,w,d)
def follow(t,w,d):
 check()
 scroll(t)
 call(t,'GrabFocus',interface='Component')
 time.sleep(.35)
 need(state(t,12) and state(t,25) and catalog()==(w,d),'focus')
 press(t)
 time.sleep(1.8)
def result(part):
 w,d=catalog()
 rows=list(walk(at(component(d),'12')))
 hits=[(p,t) for p,r,n,t in rows if r=='link' and n==names[part]]
 if not hits:return None
 need(len(hits)==2,'multiple products')
 paths=[p.rsplit('.',1)[0] for p,t in hits]
 base=min(paths,key=len)
 need(paths[0]==base and paths[1]==base+'.1' and all(route(t).split('?')[0]==ORIGIN+'/make/products/'+saved.TYPES[part] for p,t in hits),'product URL mismatch')
 card=at(at(component(d),'12'),base)
 return card
def findpart(part):
 if not result(part):
  section({'Box':'Packaging','Tarot':'Books','Letters':'Punchouts','Rings':'Punchouts'}[part])
 if not result(part):
  w,d=catalog()
  link=one(at(component(d),'12'),'link','2')
  need(route(link).startswith(GAME+'/customizable-components?'),'second page')
  follow(link,w,d)
 card=result(part)
 need(card,'check selected catalogue page')
 display(card)
 return card
def add_component(part):
 w,d=catalog()
 D=kit()
 keys=[k for k,v in D.items() if v['part']==part]
 need(part in names and keys and all(D[k]['editor_path']=='' and D[k]['status']=='component absent at inventory' for k in keys),'existing assignment')
 marker=Path('add-'+part+'.json')
 card=result(part)
 need(card and not marker.exists(),'inspect existing component')
 b=one(card,'button','Add to Game')
 scroll(b)
 check()
 call(b,'GrabFocus',interface='Component')
 time.sleep(.45)
 need(catalog()==(w,d) and state(b,12) and state(b,25) and result(part)==card and not kde_dialogs(),'identity or focus changed')
 with marker.open('x') as f:json.dump([ledger.now(),part,GAME,names[part]],f)
 press(b)
 time.sleep(2.6)
def inspect_part(part):
 w=window()
 d=editor()
 prefix=GAME+'/'+saved.TYPES[part]+'/'
 print('in component',uri(d).startswith(prefix))
 if uri(d)==GAME:inventory(d);return
 need(uri(d).startswith(prefix) and re.fullmatch('[0-9A-Fa-f-]{36}',uri(d)[len(prefix):]),'check new route')
 print(uri(d))
 display(at(component(d),'7'),125)
