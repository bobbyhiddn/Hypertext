"""One-time collection from checked controls. Does not execute a revision."""
from pathlib import Path
import hashlib,csv,json
D=Path(__file__).resolve().parent
P=D/'review'
A=P/'operator_review/ppaug-046-offline'
F=D.parent/'contours'
load=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base=load(F/'baseline/protected-inputs.json')['inputs']
table={r['id']:r for r in csv.DictReader((F/'lot-audit.csv').open())}
notes={
  'w036':'One backlit traveller at the lantern gate. Keep both banners, bundle and staff.',
  'w049':'City rubble, tumbling fire and shafts of pale light over a smoking hollow.',
  'w058':'Retain the visible tents and stakes on the left, one cart on the track, sunrise and dust.',
  'w076':'Bright stream flowing over dark rocks into a pool, with the smaller cascade on the right.'}
sources={}; observations={}
fixed=['docs/rules.md','schema/hypertext_card.schema.json','schema/hypertext_visual_descriptors.json',
 'schema/visual_descriptor.schema.json','templates/lot/v002/manifest.json','templates/phases.yml',
 'templates/card/v001/composed/manifest.json','templates/card/v001/finished-card-references.json',
 'series/2026-Q1/lots/manifest.json','scripts/pipeline/lot_gates.py']
for k,v in base.items():
 for name in ('source','print'):
  assert sha(P/v[name])==v[name+'_sha256']
 row={t:v[t] for t in ('role','label','source','source_sha256','print','print_sha256')}
 if v['role']=='Word':
  card=(P/v['source']).parents[1]
  assert sha(card/'card.json')==v['recipe_digest'] and sha(card/'prompt.txt')==v['stored_prompt_digest']
  assert ('ART_PROMPT' in v['prompt_change'])==(k in notes)
  row.update(recipe=v['recipe_digest'],stored_prompt=v['stored_prompt_digest'],
   template=v['ref_check']['template'],metadata_test=not v['original_schema_ok'],
   title_warning=v['content']['CARD_TYPE']=='TITLE',art_observation=notes.get(k))
 elif v['role']=='Lot':
  body=v['manuscript_only'].copy()
  if k=='l027':body['flavor']=v['observed_flavor']
  # Printed punctuation observed alongside the exact manuscript. Retain both.
  i=int(k[1:])
  if i in (4,6,9,13,14,17,22,27,29):body['context']=body['context'].replace("'","’")
  if i in (14,15):body['verse']=body['verse'].replace(' - ',' – ')
  r=v['rules']
  assert table[k]['master_sha256']==row['source_sha256']
  row.update(template=v['template_digest'],rules=r,observed=body,signs=v['signs'],
             old_manifest_matches=v['manifest_agrees'])
  observations[k]=dict(image=sha(D/('see%d.png'%((i-1)//6))),position=1+(i-1)%6,
    name=v['label'],size=r['card_count_label'],chapter=r['chapter_value'],
    portion=str(r['visitor_letters'])+'/'+str(r['owner_letters']),captions=table[k]['captions'],
    joins=table[k]['observed_plus'],**body,footer='SERIES: 2026-Q1 Lots',
    wording='Use printed brick line' if i==27 else 'Agrees',source=row['source_sha256'])
 sources[k]=row
assert len(sources)==122 and len(observations)==30
with (D/'lot-reading.csv').open('w') as f:
 c=csv.DictWriter(f,['id',*observations['l001']]);c.writeheader()
 for k,r in observations.items():c.writerow(dict(id=k,**r))
lock=dict(edition='Christmas 2026 / Babel Alpha',base='bdcf901f',
          protected={p:sha(P/p) for p in fixed},cards=sources)
target=A/'edition.json'
with target.open('x') as f: json.dump(lock,f,sort_keys=True,ensure_ascii=False,indent=2);f.write('\n')
with (A/'edition.sha256').open('x') as f:f.write(sha(target)+'  edition.json\n')
print('Pinned 122 source/press pairs, 90 recipe and prompt pairs, 30 observed Lots, 4 art decisions')
print('Edition lock',sha(target)[:16])

