"""End-to-end integrity of the private output, comparison and digital review evidence."""
from press import *
from register03 import tracks
from checks03 import strict
from release_check import run as links
def verify_saved():
 links()
 old=H/'print-prep-02'
 subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=old,check=True)
 proof=D/'press01'/PROOF
 deck=read(D/'run01/index.json')
 ok(len(deck)==122 and len({r['pixels'] for r in deck.values()})==122)
 for name in ['run','press']:
  a,b=D/(name+'01'),D/(name+'02')
  subprocess.run(['diff','-qr',a,b],check=True)
  if name=='run':ok(len([p for p in a.rglob('*')if p.is_file()])==487)
 c0=read(D/'comparison.json');sheet=D/'Hypertext-03-Comparison.png'
 ok(c0['cards']==['w003','w020','w023','w004','w015','w065'] and sha(sheet)==c0['sha256'])
 im=rgb(sheet)
 ok(im.size==tuple(c0['surround']))
 x0,y0=c0['offset'];dx,dy=c0['step']
 for i,k in enumerate(c0['cards']):
  x=x0+dx*(i%3);y=y0+dy*(i//3)
  ok(c.pixels(im.crop((x,y,x+750,y+1050)))==deck[k]['pixels']==c0['pixels'][i])
 for key in ['@PDF','@GUIDE','@GAPS','proof 02','spans the card']:ok(key not in (D/'Open.html').read_text(),key)
 v0=read(D/'verified01.json');ok(v0['deck']['placement_count']==240 and v0['deck']['rulers']==30 and sha(proof)==v0['pdf'])
 ok((len(v0['guide']['abilities']),len(v0['guide']['cutouts']),v0['guide']['review'])==(19,11,29))
 ctl=read(D/'plate-checks.json')
 ok(ctl['cards']==90 and ctl['candidates']==30 and ctl['hold'] and ctl['trim']==list(map(c.trimbox,tracks())))
 for k in W:
  z=read(D/'run01/checks'/(k+'.json'));strict(z)
  ok(z['geometry']['rail_id']==ctl['protected'] and z['physical']is None and not z['approved'])
 with (D/'spacing.csv').open() as f:g=list(csv.DictReader(f))
 ok(len(g)==ctl['counts']==2806 and all(int(q['surplus'])>=0 for q in g))
 now={tuple(q[:4]):q for q in list(csv.reader((D/'run01-measures.csv').open()))[1:]}
 prev={tuple(q[:4]):q for q in list(csv.reader((old/'clearance-review.csv').open()))[1:]}
 for k in K:
  key=k,deck[k]['label'],'print','Verse blocks'
  a,b=prev[key],now[key]
  ok('| '+' | '.join([key[1],a[4],a[5],b[5]])+' |'in (D/'README.md').read_text())
 print('Checks passed on both deck builds, 6 comparison trims, all gap records and the prior archive.')
def seal():
 verify_saved()
 names='inventory ink_runs fit place render clearance edition press verify_print contacts03 measure03 frame03 right03 spacing03 paired03 register03 plate03 checks03 inspect_set measures03 ledger03 regress compare03 review03 release_check finish03'.split()
 files=[D/(k+'.py')for k in names]
 files.extend(D/p for p in ['Open.html','README.md','CHECKS.md','Hypertext-03-Comparison.png','comparison.json','cards.csv','contents.json','divider-review.csv','spacing.csv','run01-measures.csv','verified01.json','emphasis.csv','plate-checks.json','negative-checks.json','proof02-divider-review.csv'])
 for root in ['run01','run02','press01','press02']:files.extend(p for p in (D/root).rglob('*') if p.is_file())
 ok(len(files)==len(set(files)))
 manifest=D/'SHA256SUMS'
 manifest.write_text(''.join(sha(p)+'  '+str(p.relative_to(D))+'\n' for p in sorted(files)))
 subprocess.run(['sha256sum','--quiet','-c',manifest],cwd=D,check=True)
 print('Manifest entries',len(files),'digest',sha(manifest)[:16])
 for p in [D/'press01'/PROOF,D/'Hypertext-03-Comparison.png']:
  print(p.name,p.stat().st_size,' '.join(sha(p)[i:i+16]for i in range(0,64,16)))
if __name__=='__main__':seal()
