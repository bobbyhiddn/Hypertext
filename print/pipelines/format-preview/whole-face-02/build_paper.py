"""Reuse only the previous study's verified type, ruler and original-image helpers."""
from pathlib import Path
folder=Path(__file__).resolve().parent
ref=folder.with_name('whole-face-01')
s=(ref/'lotpaper.py').read_text().split("data=json.loads((base/'lots.json')")[0]
s=s.replace('from fixed import get','from common import get')
s=s.replace('Hypertext-Lot-Study','Hypertext-Reading-Scale')
s=s.replace('The fifth sign and the ribbon fold','Lettering at reading size')
s=s.replace('PRINT STUDY     /     LOTS','READING SIZE     /     PROOF')
s=s.replace('from ribbon_check import study','')
s=s.replace('The guide','The guide')
body=(folder/'proof-body.txt').read_text()
s+="words=json.loads((base/'words.json').read_text())\n"+body
(folder/'reading.py').write_text(s)
v=(ref/'verify_paper.py').read_text()
for old,new in [
 ('Hypertext-Lot-Study','Hypertext-Reading-Scale'),('lotpaper-index','study-index'),
 ("base/'review/","base.with_name('whole-face-01')/'review/"),
 ("src=base/'review'/","src=base.with_name('whole-face-01')/'review'/"),
 ("len(idx['images'])==6","len(idx['images'])==17"),('len(imgs)==6','len(imgs)==17'),
 ("[str(300//scale)]","[str(round(300/scale))]"),('verified 6 rasters','verified 17 rasters')]:
 v=v.replace(old,new)
v=v.replace(" assert len(imgs)==17", """ assert len(imgs)==17
 assert Counter(a[-1] for a in idx['images'])=={1:5,1.15:6,1.2:6}
 assert Counter(a[1] for a in idx['images'])=={'w003':3,'w004':3,'l027':5,'w006':3,'w023':3}
 assert len({(a[1],a[-1],str(a[2])) for a in idx['images']})==17""")
(folder/'verify_scale.py').write_text(v)
