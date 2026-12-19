"""Compare original immutable folders, twin exports and delivery bytes."""
from pathlib import Path
from hashlib import sha256
import json,sys
p5=Path(__file__).resolve().parent
def sha5(p):return sha256(p.read_bytes()).hexdigest()
def check5(x):
 if not x:raise ValueError('deck-05 seal mismatch')
def gather5():
 paths=list(p5.glob('*.py'))+[p5/k for k in ['receipt.json','README.md','regression.json','in-card.json','verification.json','checks/pages.jpg']]
 for k,n in [('cards',267),('pages',4)]:
  a,b=[p5/(k+q) for q in ('01','02')]
  seen={p.name:sha5(p) for p in a.iterdir()}
  check5(len(seen)==n and seen=={p.name:sha5(p) for p in b.iterdir()})
  if k=='cards':check5(seen==json.loads((p5/'regression.json').read_text())['files'])
  paths.extend([*a.iterdir(),*b.iterdir()])
 for q in paths:check5(q.is_file() and not q.is_symlink())
 return {str(q.relative_to(p5)):sha5(q) for q in sorted(paths)}
def received5():
 a=json.loads((p5/'receipt.json').read_text());report=json.loads((p5/'verification.json').read_text())
 check5(a['ok'] and a['delivered'] and a['persisted'] and a['status']=='ok')
 for g,r in zip([15,20],a['attachments'],strict=True):
  p=p5/'pages01'/f'Hypertext-Lettering-{g}.pdf'
  check5(r['state']=='delivered' and r['persisted'] and p==Path(r['original_path']))
  check5(sha5(Path(r['content_ref']))==r['sha256']==report['pdf'][p.name]['sha256']==sha5(p))
  check5(p.stat().st_size==r['size_bytes'] and r['artifact_id']=='sha256:'+r['sha256'])
  print('delivered',g,r['size_bytes'],sha5(p)[:16])
if __name__=='__main__':
 received5()
 if sys.argv[1:]==['--receipts']:raise SystemExit()
 state=gather5()
 path=p5/'manifest.json'
 if sys.argv[1:]==['--create']:
  with path.open('x') as f:json.dump(state,f,sort_keys=True,indent=1)
 elif sys.argv[1:]==['--check']:check5(state==json.loads(path.read_text()))
 else:raise SystemExit('--create, --check or --receipts')
 print('verified',len(state),sha5(path)[:16])
