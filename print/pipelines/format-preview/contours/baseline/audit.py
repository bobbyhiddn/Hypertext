"""Offline source audit. No revision execution or image generation."""
from pathlib import Path
import sys,json,csv,hashlib,collections,re
from collections import Counter
out=Path(__file__).resolve().parent
root=Path('/home/cap/Code/Hypertext/.worktrees/christmas-2026')
sys.path.insert(0,str(root/'package'))
from hypertext.pipeline import daily
from hypertext.cards import validate
from hypertext.lots.rules import load_lot_rules
import jsonschema
def read(p):return json.loads(p.read_text())
def save(p,data):p.write_text(json.dumps(data,indent=1,ensure_ascii=False,sort_keys=True)+'\n')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
series=root/'series/2026-Q1'
deck=read(out.parents[2]/'christmas-2026/checks/deck.json')
lookup={('w' if row['deck']=='cards' else 'l')+f"{row['id'] or 0:03}":row for row in deck}
assert len(lookup)==len(deck)==122
lotdata={r['id']:r for r in read(series/'lots/manifest.json')['lots']}
rules={r['id']:r for r in load_lot_rules()}
schema=root/'schema/hypertext_card.schema.json'
checks=jsonschema.validators.validator_for(read(schema))(read(schema))
def assess(k,r):
 png=root/r['source'];press=root/r['print']
 assert digest(png)==r['source_sha256'] and digest(press)==r['print_sha256']
 record=dict(r)
 if not r['id']:
  record['role']='back'
 elif r['deck']=='cards':
  card=png.parents[1]
  p=card/'card.json';q=card/'prompt.txt';rev=card/'revise.txt'
  recipe=read(p);c=recipe['content'];prompt=daily.build_prompt_text(recipe)
  assert c['WORD']==r['label'] and int(c['NUMBER'])==r['id'] and p.is_absolute()
  ok,errors,warnings=validate.validate_card_file(p,schema)
  violations=[['/'.join(map(str,e.absolute_path)),e.validator,e.message[:175]] for e in checks.iter_errors(recipe)]
  raw=rev.read_text() if rev.exists() else ''
  f=daily._parse_revise_form(raw,card=recipe)
  clean=daily._parse_revise_form(daily._build_revise_content(recipe),card=recipe)
  ability=re.search(r'^(?:# )?Card_Ability: *(.*)$',raw,re.M)
  preview=ability.group(1) if ability else None
  record.update(role='Word',content=c,recipe_sha256=digest(p),prompt_sha256=digest(q),
    reserialized=prompt.strip()==q.read_text().strip(),valid=ok,errors=errors,warnings=warnings,violations=violations,
    form=dict(found=rev.is_file(),digest=digest(rev) if rev.is_file() else None,rebuild=f.rebuild,
      instructions=bool(f.instructions),changes=sorted(f.card_changes or {}),preview_ability=preview,
      ability_diff=preview!=c['ABILITY_TEXT'] if preview is not None else None,
      fresh_is_inert=not (clean.rebuild or clean.instructions or clean.card_changes)))
 else:
  m=lotdata[r['id']];s=rules[r['id']]
  assert m['recipe']==s['recipe'] and m['name']==s['name']==r['label']
  for a,b in [('cards','cards'),('chapter_value_points','chapter_value'),('portion_owner_letters','owner_letters'),('portion_visitor_letters','visitor_letters')]:
   assert m[a]==s[b],(m['name'],a,s)
  record.update(role='Lot',rules=s,manifest_claims=m['content'],manifest_agrees_with_source=m['sha256']==digest(png))
 return record
def main():
 data={k:assess(k,r) for k,r in lookup.items()}
 save(out/'source-review.json',data)
 words={k:r for k,r in data.items() if r['role']=='Word'}
 assert len(words)==90
 for name in ['reserialized','valid']:
  print(name,Counter(r[name] for r in words.values()))
 for name in ['found','rebuild','instructions','ability_diff','fresh_is_inert']:
  print(name,Counter(r['form'][name] for r in words.values()))
 print('changed fields',Counter(key for r in words.values() for key in r['form']['changes']))
 print('schema violations',Counter((e[0],e[1]) for r in words.values() for e in r['violations']).most_common(30))
 print('Warnings',Counter(w for r in words.values() for w in r['warnings']).most_common(8))
 print('manifest mismatch',[k for k,r in data.items() if r['role']=='Lot' and not r['manifest_agrees_with_source']])
 print('sample w003',data['w003']['form'],data['w003']['violations'][:8])
if __name__=='__main__':main()
