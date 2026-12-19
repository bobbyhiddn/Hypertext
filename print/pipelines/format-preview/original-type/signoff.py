from source import *
import csv
p=json.loads((out/'plan.json').read_text());proof=json.loads((out/'paper.json').read_text())
live=json.loads((out/'study-served.json').read_text());orig=json.loads((out/'served.json').read_text())
assert len(proof['rectangles'])==24 and len(proof['high_resolution'])==16 and len(proof['rulers'])==4
assert len(live['cards'])==120 and len(live['views'])==44 and len(orig['checks'])>=5
assert set(p)==set(cards)=={q['key'] for q in live['cards']}
assert len(json.loads((out/'september.json').read_text()))==122
assert (out/'published.sha256').read_bytes()==(out/'candidate.sha256').read_bytes()
assert len((out/'published.sha256').read_text().splitlines())==258
assert (base/'Hypertext-Original-Lettering.pdf').stat().st_size==13372786
with (out/'fit.csv').open() as f:
 rr=list(csv.DictReader(f))
 for r in rr:
  assert abs(float(r['target_px'])/float(r['source_px'])-1-int(r['percent'])/100)<.001
 assert {r['card'] for r in rr}==set(cards)
with (out/'exceptions.csv').open() as f:assert {x['id'] for x in csv.DictReader(f)}=={k for k,q in p.items() if q['15']['reason'] or q['20']['reason']}
for n,count in zip(('15','20'),(68,63)):
 assert sum(not x[n]['reason'] for x in p.values())==count
for a in list(base.joinpath('site').rglob('*'))+[base/'Hypertext-Original-Lettering.pdf']:
 if a.is_file():
  assert sha256(a.read_bytes()).hexdigest() not in {sha256(v.read_bytes()).hexdigest() for v in (base.parent/'type-study/Hypertext-Type-Proof.pdf',base.parent/'type-study/site/Mighty-Scatter.pdf')}
print('PASS',len(rr),'role measurements, 120 paired trials, 57 exceptions at either size. No former proof file reused.')
