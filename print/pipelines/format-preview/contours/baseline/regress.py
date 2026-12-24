"""No model, worker, compositor, signing, form execution or production writes."""
from lock import *
from collections import Counter
def main():
 lock=read(out/'protected-inputs.json')['inputs']
 src=read(out/'source-review.json')
 assert len(lock)==122 and set(lock)==set(src)
 rows=[];font=Counter();modes=Counter();regions=Counter()
 assert sum(r.get('form',{}).get('ability_diff')==True for r in src.values())==53
 assert sum(bool(r.get('form',{}).get('changes')) for r in src.values())==59
 assert sum(r.get('form',{}).get('rebuild',False) for r in src.values())==5
 assert sum(r.get('valid')==False for r in src.values())==31
 assert sum(r.get('reserialized')==False for r in src.values())==19
 assert lock['l027']['observed_flavor']!=lock['l027']['manuscript_only']['flavor']
 assert [k for k,r in lock.items() if r.get('manifest_agrees')==False]==['l027','l028']
 assert [k for k,r in lock.items() if 'MISSING' in r.get('signs','')]==['l019']
 for k,r in lock.items():
  assert not r.get('release')
  assert digest(root/r['source'])==r['source_sha256'] and digest(root/r['print'])==r['print_sha256']
  if r['role']!='Word':continue
  folder=(root/r['source']).parent
  d=read(folder.parent/'card.json')
  assert d['content']==r['content']
  a=read(folder/'fixed-elements.json')
  f=a.get('font',{})
  font[(f.get('family'),f.get('sha256','')[:12])]+=1
  b=read(folder/'visual-gate.json')
  same=a.get('face_sha256_after')==r['source_sha256']
  matches=b.get('candidate',{}).get('sha256')==r['source_sha256']
  modes[(same,matches)]+=1
  region=' '.join(sorted(a['regions']))
  regions[region]+=1
  records=out/'tests'/k
  rp=ReferencePack.read(records/'references.json')
  assert rp.references[0].sha256==r['source_sha256'] and rp.template.sha256==r['ref_check']['template']
  assert digest(records/'references.json')==r['ref_check']['pack_digest']
  assert is_inert((out/'zero-change-control.txt').read_text(),d)
  assert not is_inert(neutral.replace('false','true'),d)
  assert not is_inert(neutral+'# Card_Ability: Discard one card.\n',d)
  if not r['original_schema_ok']:metadata_only(d,read(records/'metadata-test.json'))
  rows.append([k,r['label'],r['measurement'],bool(src[k]['form']['ability_diff']),src[k]['form']['rebuild'],
    ' '.join(r['stale_fields']),r['original_schema_ok'],src[k]['reserialized'],' '.join(r['prompt_change']),
    region,f.get('family'),same,matches])
 assert len(rows)==90
 with open(out/'review.csv','w') as f:
  w=csv.writer(f);w.writerow('id label study stale_ability fresh_rebuild_requested form_fields schema_original current_prompt_matches payload_delta fixed_regions recorded_family after_fixed_matches_source old_gate_matches_source'.split());w.writerows(rows)
 print('Historical fixed-element records',font,regions,'digest pairs',modes)
 before=read((root/lock['w003']['source']).parents[1]/'card.json')
 for key in ['ABILITY_TEXT','GLOSS','STAT_LORE','WORD','ART_PROMPT','OT_VERSE_LINE','HEBREW','GREEK','TRIVIA_BULLETS']:
  fake=deepcopy(before);fake['style_guide']['game_name']='Hypertext'
  fake['content'][key]=None
  try:metadata_only(before,fake)
  except AssertionError:continue
  raise ValueError('field not protected '+key)
 print('122 pairs verified. Rejected 90 rebuilds, 90 preview changes and nine kinds of recipe changes.')
if __name__=='__main__':main()
