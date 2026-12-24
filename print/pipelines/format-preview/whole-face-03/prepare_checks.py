"""Reuse the fixed edition verifier against the new run, with independent output paths."""
from pathlib import Path
out=Path(__file__).resolve().parent
p=out.with_name('whole-face-02')/'edition_check.py'
s=p.read_text()
for a,b in [('from common import *','from context import *'),("out=here/'inspection-02'","out=OUT/'run-03'"),
            ("dest=here/'tmp'","dest=OUT/'tmp'"),("save(here/'guide-match.json'","save(OUT/'guide-match.json'")]:
    assert s.count(a)==1
    s=s.replace(a,b)
a="   assert extract('MEASUREMENT_ONLY')==z['measurements']"
assert s.count(a)==1
s=s.replace(a,a+"""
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
    assert len(z['observations']['rewards']['first'])==4""")
(out/'verify_edition.py').write_text(s)
