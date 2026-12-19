"""Test protected inputs offline. Deliberately unable to generate artwork or run a revision."""
from audit import *
from copy import deepcopy
from hypertext.gemini.reference_pack import ReferencePack
from PIL import Image
import difflib
# Descriptive control. No change request or preview values can enter as an instruction.
neutral='Rebuild: false\nRarity_Change_Request:\nAbility_Change_Request:\nStats_Change_Request:\nGeneral_Revision_Request:\n'
def is_inert(form,card):
 f=daily._parse_revise_form(form,card=card)
 return not(f.instructions or f.rebuild or f.card_changes or f.allowed_paths)
def metadata_only(before,after):
 q=deepcopy(before)
 assert q['style_guide']['game_name'] in ('Hypertext: Towerfall','Hypertext')
 q['style_guide']['game_name']='Hypertext'
 assert q==after and before['content']==after['content']
 assert daily.build_prompt_text(before)==daily.build_prompt_text(after)
 assert not validate.validate_schema(after,read(schema)) and not validate.lint_card(after)[0]
def body(prompt):
 return json.loads(next(s.split('=',1)[1] for s in prompt.splitlines() if s.startswith('EXACT_CANONICAL_CONTENT_JSON=')))
def refs(k,lock,recipe,prompt,trial):
 c=recipe['content']
 # Only the private offline snapshot path may be touched by the reference builder.
 inp=trial/'reference-inputs'/('current-'+lock['source_sha256']+'.png')
 assert inp.resolve().is_relative_to(out)
 inp.parent.mkdir(parents=True,exist_ok=True)
 if not inp.exists():inp.write_bytes((root/lock['source']).read_bytes())
 assert digest(inp)==lock['source_sha256']
 # Give the builder the standard filename in the isolated trial, without copying into any checkout.
 import os
 temp=trial/'card_1024x1536.png'
 assert temp.parent.resolve().is_relative_to(out) and not temp.exists()
 os.link(inp,temp)
 try:
  pack=daily._build_style_refs(series,current_card_path=temp,fix_mode=True,target_rarity=c['RARITY_TEXT'],
    target_type=c['CARD_TYPE'],target_recipe=recipe,target_prompt=prompt)
 finally:temp.unlink()
 pack.validate(verify_files=True)
 path=pack.write(trial/'references.json')
 p=ReferencePack.read(path,verify_files=True)
 assert p.to_dict()==pack.to_dict() and [r.role for r in p.references[:2]]==['current_card','template']
 assert p.references[0].sha256==digest(inp) and p.references[0].resolved_path(p.root)==inp
 assert all(r.role=='example' for r in p.references[2:])
 assert all((r.card_type,r.rarity)==(c['CARD_TYPE'],c['RARITY_TEXT']) for r in p.references)
 return dict(roles=[r.role for r in p.references],template=p.template.sha256,pack_digest=digest(path))
def main():
 data=read(out/'source-review.json')
 ledger=list(csv.DictReader((out.parent/'ledger.csv').open()))
 m={r['id']:r for r in ledger if r['gain']=='15'}
 lotchecks={r['id']:r for r in csv.DictReader((out.parent/'lot-audit.csv').open())}
 temps={r['cards']:r for r in read(root/'templates/lot/v002/manifest.json')['templates']}
 assert len(temps)==3 and len(m)==120
 holds=Counter();colors=Counter();locks={};diff=Counter()
 (out/'zero-change-control.txt').write_text(neutral)
 for k,row in data.items():
  assert row==assess(k,lookup[k])
  r={key:row[key] for key in ['source','print','label','source_sha256','print_sha256','role']}
  if row['role']=='back':locks[k]=r;continue
  assert row['source_sha256']==m[k]['source_sha256'] and row['print_sha256']==m[k]['print_sha256']
  r.update(measurement=m[k]['study_status'],review=m[k]['check'],release=False)
  trial=out/'tests'/k
  if row['role']=='Word':
   trial.mkdir(parents=True,exist_ok=True)
   p=(root/row['source']).parents[1]
   card=read(p/'card.json');c=card['content']
   assert is_inert(neutral,card) and not is_inert((p/'revise.txt').read_text(),card)
   assert not is_inert(daily._build_revise_content(card),card)
   assert row['form']['ability_diff']==('ABILITY_TEXT' in row['form']['changes'])
   x=deepcopy(card);x['style_guide']['game_name']='Hypertext'
   metadata_only(card,x)
   if not row['valid']:
    assert row['violations']==[['style_guide/game_name','const',"'Hypertext' was expected"]]
    save(trial/'metadata-test.json',x)
    assert validate.validate_card_file(trial/'metadata-test.json',schema)[0]
    holds['game metadata']+=1
   prompt=daily.build_prompt_text(card);stored=(p/'prompt.txt').read_text()
   old=body(stored);new=body(prompt);delta=sorted(t for t in old.keys()|new.keys() if old.get(t)!=new.get(t))
   diff[tuple(delta)]+=1
   assert old['ABILITY_TEXT']==new['ABILITY_TEXT']==c['ABILITY_TEXT']
   assert all(new['STAT_'+t]==0 and c['STAT_'+t] in range(1,6) for t in ('LORE','COMPLEXITY','CONTEXT'))
   assert set(delta)<=set(['ART_PROMPT','STAT_LORE','STAT_COMPLEXITY','STAT_CONTEXT'])
   if not row['reserialized']:
    (trial/'prompt.diff').write_text(''.join(difflib.unified_diff(stored.splitlines(True),prompt.splitlines(True),'stored','today')))
   r.update(content=c,recipe_digest=row['recipe_sha256'],original_schema_ok=row['valid'],prompt_change=delta,
    stored_prompt_digest=row['prompt_sha256'],diagnostic_prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),
    stale_fields=row['form']['changes'],ref_check=refs(k,row,card,prompt,trial))
   colors[(c['CARD_TYPE'],c['RARITY_TEXT'])]+=1
  else:
   s=row['rules'];temp=temps[s['cards']];path=root/temp['path']
   assert digest(path)==temp['sha256'] and Image.open(path).size==(1024,1536)
   assert [s[a] for a in ['chapter_value','owner_letters','visitor_letters']]==[temp[a] for a in ['chapter_points','owner_letters','visitor_letters']]
   assert lotchecks[k]['master_sha256']==row['source_sha256']
   r.update(rules=s,template_digest=digest(path),manifest_agrees=row['manifest_agrees_with_source'],
    signs=lotchecks[k]['separator_x_native'],manuscript_only=row['manifest_claims'])
   if k=='l027':r.update(observed_flavor='With brick for stone, they raised a monument to pride.')
  locks[k]=r
 print('tested',sum(colors.values()),'Word packs',len(colors),'cells',len(lotchecks),'Lots',len(temps),'templates',holds,diff)
 assert len(locks)==122 and sum(colors.values())==90 and len(lotchecks)==30
 save(out/'protected-inputs.json',dict(use='Offline evidence only. Release prohibited.',inputs=locks))
if __name__=='__main__':main()
