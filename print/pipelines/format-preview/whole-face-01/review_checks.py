"""Read-only evidence checks. Run from this folder with python3 -B review_checks.py."""
from pathlib import Path
import json,csv,hashlib
from collections import Counter
from verify_paper import check
root=Path(__file__).resolve().parent
repo=root/'review'
def read(path):return json.loads((root/path).read_text())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
edition=read('review/operator_review/ppaug-046-offline/edition.json')['cards']
assert len(edition)==122
for k,card in edition.items():
 for key in ('source','print'):
  assert sha(repo/card[key])==card[key+'_sha256'],(k,key)
print('122 source / print pairs')
ev=read('run-01/source-review.json')
assert len(ev)==240
assert {(r['id'],r['gain']) for r in ev}=={(k,n) for k,d in edition.items() if d['role']!='back' for n in (15,20)}
for row in ev:
 k=row['id'];n=row['gain']
 z=root/'run-01'/f'{k}-{n}'
 assert row==json.loads((z/'source-receipt.json').read_text())
 assert all(row[key] is False for key in ('model_called','rendered','released'))
 assert row['source_sha256']==edition[k]['source_sha256']
 assert sha(z/'layout.txt')==row['layout_sha256']
 if k.startswith('w'):
  assert len(row['counts'])==3 and row['rarity'] and row['cost']
  assert all(0<=v<=5 for v in row['counts'].values())
 else:assert row['icon_fill'] and bool(row['missing'])==(k=='l019')
print('240 source-only reviews, 0 candidate images')
lots=read('lots.json');wc=read('fixed-pips.json');jj=read('unresolved.json')
assert len(lots)==30 and len(wc)==90 and len(jj)==16
with (root/'lot-reading.csv').open() as f:
 rows=list(csv.DictReader(f))
assert len(rows)==30 and {r['id'] for r in rows}==set(lots)
for n in ['15','20']:
 chart={k:v[n]['row'] for k,v in lots.items() if v[n]['row']}
 assert len(chart)==25 and sorted(k for k,z in chart.items() if not z['fits'])==([] if n=='15' else ['l024'])
 assert all(z['vertical']>=4 and z['min_gap']>=5 and z['width']<=z['span'] for z in chart.values() if z['fits'])
 assert all(z[n]['ribbon']['notch_limit']==(16 if n=='15' else 4) and not z[n]['ribbon']['old_notch_usable'] for z in lots.values())
 assert {k for k,v in wc.items() if v[n]['state']=='source'}==set(jj)
 assert sorted(k for k,v in wc.items() if v[n]['state']=='short')==([] if n=='15' else ['w013'])
 assert all(a>=623 for v in wc.values() for tag,a,b,cols in v[n].get('reclaim',[]))
 for k,d in jj.items():
  a=d['projections'][n]
  assert ' '.join(a['text']).split()==d['tokens'] and max(a['widths'])<=878
  if k in ('w003','w004'):
   assert len(a['text'])==4
   assert all(s.split()[-1] not in ('CONTEXT','LORE') and s.split()[0]!='or' for s in a['text'])
 assert all(jj[k]['projections'][n]['spare']<0 for k in ['w006','w023'])
 print(n,Counter(v[n]['state'] for v in wc.values()),'forecast deficits',[(k,d['projections'][n]['spare']) for k,d in jj.items() if d['projections'][n]['spare']<0])
check()
