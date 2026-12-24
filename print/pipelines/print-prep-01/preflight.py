"""Check the Christmas sources, previous reference deck and the four paired-language studies.
Run from this folder with python3 -B preflight.py. No production files are written."""
import csv,sys,json,hashlib
from pathlib import Path
from PIL import Image
P=Path(__file__).resolve().parent
H=P.parent
F=H/'format-preview'
M=F/'matched-01'
G=H/'illustrated/fold-03'
sys.path.insert(0,str(F/'frame-check-01'))
from inputs import sources,read,rgb,data,digest,bleed,R,check,trim
def verify():
 _,inventory=sources()
 pinned=read(F/'frame-check-01/proof/geometry.json')
 check(json.loads(json.dumps(inventory['checked']))==pinned['checked'] and inventory['edition']==pinned['edition'])
 catalogue=read(M/'cards.json')
 rows=catalogue['cases']['F20']
 ids=[f'w{j:03d}' for j in range(1,91)]+[f'l{j:03d}' for j in range(1,31)]
 check([q['id'] for q in rows]==ids and len(set(ids))==120)
 ref={q['id']:q for q in rows}
 book=G/'first'
 check(digest(book/'Hypertext-Folding-Guide-03.pdf')==read(G/'together.json')['guide'])
 cuts=read(book/'cuts.json')
 citations=list(csv.DictReader((book/'abilities.csv').open()))
 check(len(cuts)==11 and len(citations)==19)
 for a in citations:
  r=rows[int(a['Number'])-1]
  check((r['label'],r['ability'])==(a['Name'],a['Printed ability']),a['Name'])
 for a in cuts:
  r=ref[a['card']]
  native=rgb(F/r['source']/(r['stem']+'-native.png'))
  check(data(native.crop(a['crop']))==a['guide']==a['matched']['F20']['window'],a['card'])
 facts=read(F/'trivia-01/selection.json')
 stats={'facts':0,'slots':0,'joins':0}
 work=[]
 for t in read(H/'christmas-2026/checks/deck.json'):
  k=('w' if t['deck']=='cards' else 'l')+str(t['id']).zfill(3)
  im=rgb(R/t['source']);pg=rgb(R/t['print'])
  check(pg.size==(825,1125) and im.size==((1024,1536) if t["id"] else (848,1264)),k)
  if t["id"]:
   fit=im.resize((689,1034),Image.Resampling.LANCZOS)
   mat=Image.new('RGB',pg.size,pg.getpixel((0,0)))
   mat.paste(fit,(68,45))
   check(data(mat)==data(pg),k,'frame')
  candidate=None
  if t['id']==0:
   candidate=M/catalogue['backs'][k]['file']
   check(digest(candidate)==catalogue['backs'][k]['sha'] and data(rgb(candidate))==data(pg.crop(bleed)))
   state='Original back verified'
  else:
   r=ref[k]
   f=F/r['source']/(r['stem']+'.png')
   ledger=f.with_suffix('.json')
   check(t['label']==r['label'] and digest(ledger)==r['ledger'] and digest(f)==r['front'],k)
   z=read(ledger)
   check(z['source']['source_sha256']==t['source_sha256'] and z['source']['print_sha256']==t['print_sha256'],k)
   check(z['gain']==20 and not z.get('held') and z['card']==k and z['layout']=='F',k)
   check(r['facts']==len(facts[k]['facts'])==(3 if k[0]=='w' else 0))
   for key in stats:stats[key]+=r.get(key,0)
   if k in inventory['checked']:
    state='Paired-language sample'
    candidate=Path(inventory['checked'][k]['study'])
    check(data(rgb(candidate))!=r['trim'],k,'older layout reused')
   elif k[0]=='l':
    candidate=f
    check(r['joins']==r['slots']-1 and 5<=r['slots']<=7 and z['joins']==r['joins'])
    state='Lot proof for review, separate rewards'
   else:state='Needs paired-language layout'
  if candidate:check(rgb(candidate).size==trim,k)
  work.append(dict(id=k,name=t['label'],action=state,source=t['source'],source_sha256=t['source_sha256'],
    original_print=t['print'],print_sha256=t['print_sha256'],
    proof=str(candidate.relative_to(H)) if candidate else '',proof_sha256=digest(candidate) if candidate else ''))
 check(len(work)==len(set(x['id'] for x in work))==122)
 check(stats==dict(facts=270,slots=170,joins=140),stats)
 check(sum(not w['proof'] for w in work)==86)
 print('122 source and frame checks, 2 exact backs, 4 paired samples, 86 Word layouts outstanding, 30 Lot candidates')
 print('Prior +20 reference deck',stats,'Guide references',len(citations),'windows',len(cuts))
 return work
if __name__=='__main__':
 work=verify()
 with (P/'source-check.csv').open('w',newline='') as f:
  out=csv.DictWriter(f,fieldnames=list(work[0]));out.writeheader();out.writerows(work)

