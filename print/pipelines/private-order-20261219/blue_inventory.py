import ledger as L
import csv,os,shutil
from pathlib import Path
from collections import Counter
OLD=Path('/home/cap/deliveries/hypertext/towerfall-20261219/Hypertext-Towerfall')
BLUE=Path('/home/cap/deliveries/hypertext/towerfall-blue-20261219/Hypertext-Towerfall')
assert L.KIT==BLUE and L.KIT.resolve()==BLUE
def prev(k):
 assert k in ['Insert-outside','Box-bottom']
 return OLD/('Upload/Box/Insert-Outside.png' if k=='Insert-outside' else 'Upload/Box/Box-Bottom.png')
if __name__=='__main__':
 blue=L.current()
 before=Path('Image-checks.csv')
 saved=Path('Image-checks-before-blue.csv')
 if not saved.exists():
  with saved.open('xb') as out:out.write(before.read_bytes())
 rows={r['slot']:r for r in csv.DictReader(saved.open(encoding='utf-8-sig'))}
 assert rows.keys()==blue.keys()
 diff=[k for k in blue if rows[k]['digest']!=blue[k]['digest']]
 assert set(diff)=={'Insert-outside','Box-bottom'}
 assert all(rows[k]['expected']==blue[k]['expected'] for k in blue)
 for k in diff:
  assert L.sha(prev(k))==rows[k]['digest'] and not rows[k]['saved_sha256']
  assert rows[k]['status'] in ['component absent at inventory','saved preview reopened, image unverified']
 if 'blue kit selected' not in L.EVENTS.read_text():
  for k in diff:
   L.log(k,event='blue kit selected',edition=BLUE.parent.name,prior_digest=rows[k]['digest'],expected_digest=blue[k]['digest'],status='prior insert reopened, compare original' if k=='Insert-outside' else 'component absent at inventory',saved_sha256='')
 print('changed only',diff)
 L.export()
