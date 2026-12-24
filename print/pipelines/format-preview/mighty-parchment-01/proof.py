"""Run from this directory with python3 -B proof.py NEW_DIRECTORY."""
from highlights import *
dst=ROOT/sys.argv[1]
dst.mkdir()
bg,out,trim,z,levels,diff=make()
require(not diff)
for key in ('tiles','lines','contacts','gaps','fields','gain','source'):
    require(z[key]==base[key],key)
delta=ImageChops.difference(previous,out).getbbox()
require(delta[0]>=52 and delta[1]>=635 and delta[2]<=981 and delta[3]<=1233)
edits=ImageChops.difference(previous_trim,trim).getbbox()
require(edits[0]>=62 and edits[1]>=431 and edits[2]<=695 and edits[3]<=842)
z['audit']=c.audit_face(out,trim,z)
z['negative']=c.negatives(out,trim,z)
require(len(z['negative'])==8)
z['highlights']=levels
z['baseline']=c.digest(sheet)
z['requirements']=['REQ-PPAUG-046','REQ-PPAUG-048','REQ-PPAUG-052','REQ-PPAUG-053']
z['change_from_column']=[delta,edits]
z['paper_samples']=samples
z['dependencies']={p.name:c.digest(p) for p in sorted(ROOT.glob('*.py'))}
z['geometry_manifest']=c.digest(G/'SHA256SUMS')
z['source_paper']=[ImageStat.Stat(swatch(b)).mean for b in bands]
z['study_paper']=[ImageStat.Stat(bg.crop(b)).mean for b in [(98,734,465,1164),(535,669,939,903),(535,971,939,1215)]]
for rgb in z['study_paper']:
    require(all(abs(k-ref)<tol for k,ref,tol in zip(rgb,(232,194,137),(12,15,20))))
name='MIGHTY-parchment.png'
trim.save(dst/name,dpi=(300,300))
require(Image.open(dst/name).tobytes()==trim.tobytes())
canvas=Image.new('RGB',(1590,1189),'#122337')
d=ImageDraw.Draw(canvas)
for x,a,title in [(30,previous_trim,'Previous column'),(810,trim,'Matched parchment')]:
    d.rectangle((x-2,107,x+751,1160),fill='#B58D56')
    c.title_line(d,x+375,title,'')
    canvas.paste(a,(x,109))
second='MIGHTY-comparison.png'
canvas.save(dst/second,dpi=(300,300))
for x,a in [(30,previous_trim),(810,trim)]:
    require(Image.open(dst/second).crop((x,109,x+750,1159)).tobytes()==a.tobytes())
z['outputs']={n:c.digest(dst/n) for n in [name,second]}
(dst/'checks.json').write_text(json.dumps(z,ensure_ascii=False,sort_keys=True,indent=2))
print(z['outputs'],edits,z['negative'],sum(a['missed'] for a in z['checks']))

