from pathlib import Path
import hashlib,json,sys
r=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check(value):
 if not value:raise ValueError('frozen study mismatch')
def inventory():
 paths=list(r.glob('*.py'))+[r/name for name in ('README.md','receipt.json','verification.json','remaining.json','cards.json','checks/regression.json','checks/pages.jpg')]
 check(sha(r/'cards.json').startswith('078c3bd4a111d9a41422'))
 check(sha(r/'remaining.json').startswith('44252c4661fc67b8'))
 check(sha(r.parent/'deck-03/manifest.json').startswith('cacde0757a70ef94'))
 for section,n in [('cards',1369),('pages',4)]:
  a,b=[r/(section+q) for q in ['01','02']]
  aa={p.name:sha(p) for p in a.iterdir()};bb={p.name:sha(p) for p in b.iterdir()}
  check(aa==bb and len(aa)==n)
  if section=='cards':check(aa==json.loads((r/'cards.json').read_text()))
  paths.extend(list(a.iterdir())+list(b.iterdir()))
 for p in paths:check(p.is_file() and not p.is_symlink())
 return {str(p.relative_to(r)):sha(p) for p in sorted(paths)}
path=r/'manifest.json'
if __name__=='__main__':
 a=inventory()
 if sys.argv[1:]==['--create']:
  with path.open('x') as f:f.write(json.dumps(a,sort_keys=True,indent=1)+'\n')
 elif sys.argv[1:]==['--check']:check(a==json.loads(path.read_text()))
 else:raise SystemExit('--create or --check')
 print('verified',len(a),sha(path)[:16])
