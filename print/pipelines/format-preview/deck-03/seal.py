"""Verify frozen proofs and viewer. Exclude scratch and subsequent output folders."""
from pathlib import Path
import hashlib,json,sys
root=Path(__file__).resolve().parent
F=root.parent
web=F/'panels-web-02'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def collect():
 paths=list(root.glob('*.py'))+[root/v for v in ('README.md','verification.json','receipt.json','checks/pages.jpg','checks/regression.json')]
 for group,n in [('source',2),('lots',570),('words',38),('pages',4)]:
  a,b=(root/f'{group}0{q}' for q in [1,2])
  left={p.name:sha(p) for p in a.iterdir()}
  if len(left)!=n or left!={p.name:sha(p) for p in b.iterdir()}:raise ValueError(group)
  paths.extend(list(a.iterdir())+list(b.iterdir()))
 paths.extend(web/v for v in ['README.md','publication.json','assemble.py','pixels.py','layout.py','publishcheck.py','compare.py','inspect.mjs','links.mjs','verify.mjs','test.mjs','full.mjs','sample.mjs'])
 paths.extend((web/'src').glob('*'))
 for v in ['local','live']:
  paths.extend(web/'checks'/(v+name) for name in ['-compare.json','-panels.json'])
 for v in ['local','served']:paths.append(web/'checks'/(v+'.sha256'))
 a=(web/'checks/local.sha256').read_text()
 if a!=(web/'checks/served.sha256').read_text():raise ValueError('different viewer')
 refs={s.split('  ',1)[1]:s.split('  ',1)[0] for s in a.splitlines()}
 actual={str(p.relative_to(web/'site')):sha(p) for p in (web/'site').rglob('*') if p.is_file()}
 if refs!=actual or len(actual)!=261:raise ValueError('viewer mismatch')
 for p in paths:
  if p.is_symlink() or not p.is_file():raise ValueError(p)
 return {str(p.relative_to(F)):sha(p) for p in sorted(paths)}
if __name__=='__main__':
 path=root/'manifest.json'
 state=collect()
 if sys.argv[1:]==['--check']:
  if json.loads(path.read_text())!=state:raise ValueError('seal mismatch')
 elif sys.argv[1:]==['--create']:
  with path.open('x') as f:f.write(json.dumps(state,indent=1,sort_keys=True)+'\n')
 else:raise SystemExit('--create or --check')
 print('verified',len(state),sha(path)[:16])
