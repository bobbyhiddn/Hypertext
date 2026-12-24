"""Cross-check fold-02 against the *current* deck and both sizing guides."""
from context import *
import subprocess
guide=here.parents[1]/'illustrated/fold-02'
kit=here.parents[1]/'christmas-2026'
out=OUT/'run-03'
def compare():
 d=read(kit/'checks/deck.json')
 g=read(guide/'panels.json')
 press=read(guide/'press.json')
 pdf=guide/'Hypertext-The-Folding-Guide.pdf'
 assert len(g)==32 and press['folded_pt']==[171,243] and press['layers']==16
 assert press['loaded_box'] is None
 assert len(d)==len(edition)==122
 subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=guide,check=True)
 subprocess.run(['python3','-B','accept.py'],cwd=guide,check=True)
 full=read(out/'inspection.json')
 assert len(full['plans'])==240 and len(full['backs'])==2
 by_tag={r['id']+'-'+str(r['gain']):r for r in full['plans']}
 def key(r):return ('w' if r['deck']=='cards' else 'l')+f"{(r['id'] or 0):03}"
 assert {key(r) for r in d}==set(edition)
 track={}
 for r in d:
  k=key(r);q=edition[k]
  for part in ('source','print'):
   assert r[part]==q[part] and hashfile(ref/'review'/q[part])==r[part+'_sha256']==q[part+'_sha256']
   assert hashfile(repo/r[part])==q[part+'_sha256']
   if q['role']=='back':assert full['backs'][k][part]==q[part+'_sha256']
  if q['role']=='back':continue
  for n in (15,20):
   tag=k+'-'+str(n);folder=out/tag;z=read(folder/'limits.json')
   assert z['id']==k and z['gain']==n and z['label']==q['label']
   assert z['source_sha256']==q['source_sha256'] and z['print_sha256']==q['print_sha256']
   assert all(z[x] is False for x in ('candidate','live_request','art_approved','print_approved','released'))
   assert hashfile(folder/'guide.txt')==z['guide_sha256']==by_tag[tag]['guide_sha256']
   lines=(folder/'guide.txt').read_text().splitlines()
   def extract(key):
    v,=[l[len(key)+1:] for l in lines if l.startswith(key+'=')]
    return json.loads(v)
   assert extract('MEASUREMENT_ONLY')==z['measurements']
   assert z['contract']=='hypertext/full-face-measurement/v3' and z['original_control']
   assert hashfile(folder/'limits.json')==by_tag[tag]['limits_sha256']
   assert z['controls_sha256']==hashfile(OUT/'regions.json')
   assert z['previous_guide_sha256']==hashfile(here/'inspection-02'/tag/'guide.txt')
   if k.startswith('w'):
    data=read(OUT/'heading-probe.json')[k]
    assert data['boxes']['145']==z['observations']['heading']['box']
    assert abs(z['measurements']['grow_heading_to']-data['heights']['145']*(1+n/100))<1e-5
    if k in ('w006','w023') and n==15:
     assert z['measurements']['uncertainty_px']==1
     assert z['measurements']['remaining']=={'w006':2,'w023':5}[k]
   else:
    assert len(z['observations']['plus'])==q['rules']['cards']-1-(k=='l019')
    assert z['observations']['missing_after']==([4] if k=='l019' else [])
    assert len(z['observations']['rewards']['first'])==4
   assert lines[-2].startswith('NEGATIVE GRAMMAR: ') and all(v in lines[-2] for v in extract('GLOBAL')['negative'])
   c=extract('EXACT_CANONICAL_CONTENT_JSON')
   if k[0]=='w':
    recipe=read((ref/'review'/q['source']).parents[1]/'card.json')['content']
    assert all(recipe[u]==c[u] for u in ('ABILITY_TEXT','CARD_TYPE','WORD','STAT_LORE','STAT_CONTEXT','STAT_COMPLEXITY'))
    pattern=extract('STRUCTURE')['stat_pips']
    states=json.loads(pattern[pattern.index('{'):])
    for label in ('LORE','CONTEXT','COMPLEXITY'):
     count=c['STAT_'+label]
     assert states[label]==['filled']*count+['empty']*(5-count)
    track[c['WORD']]=[str(r['id']),c['CARD_TYPE'],c['RARITY_TEXT'],str(c['STAT_LORE']),
                  str(c['STAT_CONTEXT']),str(c['STAT_COMPLEXITY']),c['ABILITY_TEXT']]
   else:
    assert c['title']==q['rules']['name'] and all(c[a]==v for a,v in q['observed'].items())
    assert c['diagram']['between']==['+']*(q['rules']['cards']-1)
    if k=='l002':
     assert c['diagram']['slot_labels']==['NOUN','VERB','ADJECTIVE','NAME','TITLE']
     m=z['measurements']
     assert m['origin_x']==m['center_x'] and m['move_y']==0
 assert len(track)==90
 ability=list(csv.reader((guide/'abilities.csv').open()))[1:]
 assert len(ability)==19 and all(track[row[0]]==row[1:] for row in ability)
 findings=list(csv.DictReader((guide/'review.csv').open(encoding='utf-8-sig')))
 assert [r['Finding'] for r in findings]==['F%02d'%i for i in range(1,30)]
 dest=OUT/'tmp'
 dest.mkdir(exist_ok=True)
 subprocess.run(['pdfimages','-png',str(pdf),str(dest/'guide')],check=True)
 seq=[(panel,t) for panel,v in g.items() for t in v['images']]
 assert [t['card'] for _,t in seq]==[2,2,-2,-2,-2,-2,-2,31,63,1,38]
 crops=[]
 for j,(panel,t) in enumerate(seq):
  k=('w' if t['card']>0 else 'l')+('%03d'%abs(t['card']))
  im=source(k).crop(tuple(t['crop']))
  embedded=Image.open(dest/('guide-%03d.png'%j)).convert('RGB')
  assert im.size==embedded.size and im.tobytes()==embedded.tobytes()
  assert hashlib.sha256(im.tobytes()).hexdigest()==t['sha256']
  crops.append(dict(panel=panel,id=k,illustration=t['crop'],sha256=t['sha256']))
 save(OUT/'guide-match.json',dict(guide=hashfile(pdf),crops=crops,panels=32,examples=19,findings=29,
   source_pairs=122,plans=240,edition='Christmas source only',new_faces=0,
   matched_final_edition=False,printed_reading=None,uncoached_chapter=None,loaded_box=None))
 print('122 pairs, 240 guides, 11 original crops, 32 panels, 19 ability records, 29 findings.')
if __name__=='__main__':compare()
