"""Reopen the printer's saved work and check every field without pressing Proof."""
from staging_report import *
import sets_ui as extra
def require_game(d,D):
 d,links=game(d)
 checklist(links)
 urls={v['editor_path'] for v in D.values()}
 old=Path('poker-before.txt').read_text().splitlines()[0]
 need(len(urls)==8 and len(links)==9 and urls==set(links)-{old},'game changed')
 need(old.startswith(GAME+'/PokerFolio/') and links[old]=='Untitled Poker Folio Set','old folio')
 need(doc(window())==d and uri(d)==GAME and not kde_dialogs(),'project unavailable')
 return d,links,old

def after(d,D):
 d,links,old=require_game(d,D)
 d=privacy()
 d,links,old=require_game(d,D)
 for a in ('W','L'):
  d=to_deck(d,D,a)
  scan_deck(d,D,a)
  d,links,old=require_game(d,D)
 for a in ('H','G'):
  d=select_group(d,a)
  need(uri(d)==known()[a],'check alphabet')
  set_read(d,D,'Letters',alphabet(a))
  print(titles[a],uri(d),len(alphabet(a)),flush=True)
  d,links,old=require_game(d,D)
 return d
def second(d,D):
 d,links,old=require_game(d,D)
 rows=[]
 for part,codes in [('Rings',['Rings']),('Tarot',['Learn','Table'])]:
  u=D[codes[0]+'-face']['editor_path']
  d=ready_link(d,links[u],u)
  time.sleep(1.7)
  extra.set_read(d,D,part,codes)
  rows.append([part,u,len(codes)*2,'all require proof'])
  d,links,old=require_game(d,D)
 d=ready_link(d,links[box_url],box_url)
 time.sleep(1.6)
 for k in ('Box-top','Box-bottom'):
  need(slot(d,D,k,box(d,k),True)[2]=='Needs to be proofed.','check box')
 rows.append(['Small Stout Box',uri(d),2,'both require proof'])
 d,links,old=require_game(d,D)
 d=ready_link(d,links[INSERT],INSERT)
 time.sleep(1.6)
 insert(d,D)
 need(len([n for p,r,n,t in scan(d) if r=='button' and n=='Needs to be proofed.'])==1,'insert proof')
 rows.append(['Small Stout Tarot Insert',uri(d),1,'requires proof'])
 print(rows,flush=True)
 d,links,old=require_game(d,D)
 d=ready_link(d,links[old],old)
 time.sleep(1.7)
 ensure(d)
 seen=[]
 for p,r,n,t in scan(d):
  if r in ('spin button','entry') and ('Copies' in n or n=='Name'):
   seen.append([p,r,n,text(t)])
  elif r in ('static','heading','button','image','alert','section') and (r not in ('section','static') or re.search(r'proof|upload|empty|must|total|per set|copies|error|warning|image|print|add |^0$|required',n,re.I)):
   seen.append([p,r,n[:185]])
 print('Pre-existing folio',seen[:35])
 f=Path('other-read-'+str(time.time_ns())+'.json')
 f.write_text(json.dumps(dict(time=ledger.now(),game=GAME,checks=rows,poker_folio=old,editor=seen),indent=2))
 need(not any('preview' in r or 'Download' in r for r in seen),'inspect old folio')
 need(any('0 total poker folios' in str(r).lower() for r in seen),'check folio count')
 d,links,old=require_game(d,D)
 return d
def summary(d,D):
 d,links,old=require_game(d,D)
 out=[]
 for p,r,n,t in scan(d):
  if r in ('entry','spin button'):
   if r=='spin button' or 'Quantity' in n or 'Copies' in n:out.append([p,r,n[:65],text(t)[:12]])
  elif r in ('button','image','link','static','label','heading','alert','section','table cell'):
   if n and (r=='alert' or re.search(r'cannot|not fit|we do not|recommend|^\$|^\d|proof|cart|warn|shipping|deliver|fees?|^Untitled|^Hypertext|^Cost|incomplete|required',n,re.I)):
    out.append([p,r,n[:350]])
 print('Final game',out[:75])
 Path('order-read-'+str(time.time_ns())+'.json').write_text(json.dumps(dict(time=ledger.now(),game=GAME,links=links,editor=out),indent=2))
 ensure(d)
 return d

