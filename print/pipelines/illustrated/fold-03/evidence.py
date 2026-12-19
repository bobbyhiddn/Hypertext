"""Read-only source checks. Matched artwork and independent edition comparisons for reading proof 03."""
from pathlib import Path
from hashlib import sha256
import csv, json, re, html, io, subprocess as sp
from PIL import Image
import edition
D=edition.output()
K=edition.BASE/'christmas-2026'
COV=K/'checks/playtest-review/coverage'
O=K.parent/'format-preview/original-type'
G=Path('/home/cap/Code/Hypertext-Game')
S=Path('/home/cap/Code/Hypertext/.worktrees/christmas-2026')
P=D/edition.TITLE
catalog=json.loads((D/'panels.json').read_text())
def norm(x):return ' '.join(x.split())
panels={k:norm(' '.join(x['text'] for x in a['text'])) for k,a in catalog.items()}
def cmd(*args,cwd=D):
 return sp.check_output(args,cwd=cwd,text=True,stderr=sp.STDOUT)
def checkfiles():
 for directory,rev in [(S,'bdcf901f'),(G,'c23a33e')]:
  assert cmd('git','rev-parse','HEAD',cwd=directory).startswith(rev)
 for a,b in ((O,'SHA256SUMS'),(O,'checks/fold-01-inputs.sha256'),(K,'SHA256SUMS'),(COV,'outputs.sha256')):
  cmd('sha256sum','--quiet','-c',b,cwd=a)
 for n in ('cards','lots'):
  assert (K/f'checks/{n}.lua').read_bytes()==(G/f'data/{n}.lua').read_bytes()
 # Compare the complete embedded rules to the source using the original renderer.
 prog="""import markdown
from pathlib import Path
s=markdown.Markdown(extensions=['tables','toc','sane_lists']).convert(Path('docs/rules.md').read_text())
print(s.replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>').replace('<h1 ','<h2 ').replace('</h1>','</h2>'))"""
 book=cmd('/home/cap/Code/Hypertext/.venv/bin/python','-IB','-c',prog,cwd=S).strip()
 page=(K/'Hypertext-Reference.html').read_text()
 assert book in page
 data=json.loads((K/'checks/deck.json').read_text())
 assert len(data)==122
 track={}
 for r in data:
  for which in ('source','print'):
   p=S/r[which]; assert sha256(p.read_bytes()).hexdigest()==r[which+'_sha256']
  if r['deck']!='cards' or not r['id']:continue
  v=json.loads((S/r['source']).parents[1].joinpath('card.json').read_text())['content']
  ability=v['ABILITY_TEXT']; idx=r['id']
  assert html.escape(ability) in page
  track[r['label']]=[idx,v['CARD_TYPE'],v['RARITY_TEXT'],v['STAT_LORE'],v['STAT_CONTEXT'],v['STAT_COMPLEXITY'],ability]
 assert len(track)==90
 assert [track[k][1] for k in ('EARTH','BUILD','MIGHTY','SETH','KEEPER')]==['NOUN','VERB','ADJECTIVE','NAME','TITLE']
 assert [int(track[k][3]) for k in ('GRACE','BUILD')]==[5,3] and int(track['MIGHTY'][4])==4
 assert [track[k][2] for k in ('GRACE','SODOM','HEAR')]==['GLORIOUS','RARE','COMMON']
 # source excerpts kept beside the panel review, for the smaller edge cases too
 with (D/'abilities.csv').open('w',newline='') as f:
  wr=csv.writer(f);wr.writerow(['Name','Number','Type','Rarity','Lore','Context','Complexity','Printed ability'])
  for name in 'BUILD EARTH GRACE HEAR CANAAN MIGHTY SCATTER ARK COVENANT SODOM FILLED ELDER MESSENGER FLOOD DEEP PLANT TILLER METHUSELAH STRANGER'.split():
   wr.writerow([name]+track[name])
 print('Complete printed-reference rules body equals rules.md. Both Lua data files match. All 122 sources and prints and all 90 abilities verified.')
 # Independent extraction of each scene and each Lot icon from the PDF
 raw=cmd('pdfimages','-list',P)
 assert raw.count(' image ' )>=11
 folder=D/'embedded';folder.mkdir(exist_ok=True)
 cmd('pdfimages','-png',P,folder/'art')
 seq=[t for a in catalog.values() for t in a['images']]
 assert len(seq)==11 and len(list(folder.glob('art-*.png')))==11
 proof=[]
 for j,t in enumerate(seq):
  i=t['card']
  r=next(x for x in data if x['id']==abs(i) and x['deck']==('cards' if i>0 else 'lots'))
  im=Image.open(S/r['source']).convert('RGB').crop(tuple(t['crop']))
  file=Image.open(folder/f'art-{j:03}.png').convert('RGB')
  from compare import artwork
  proof.append(artwork(j,t,file,im))
 edition.write(D/'cuts.json',proof)
 assert [t['card'] for t in seq]==[2,2,-2,-2,-2,-2,-2,31,63,1,38]
 print('11 PDF images agree with 66 native windows. One six-pixel change above the third symbol.')
def replays():
 out=[]
 for args,cwd in [(['python3','-IB',COV/'check.py'],D),(['node',K/'checks/test_reference.js'],D)]+[(['lua5.1',v],G) for v in [K/'checks/grace.lua','tests/rules.lua','tests/cards.lua','tests/determinism.lua','tests/conservation.lua']]:
  a=cmd(*args,cwd=cwd)
  print(a.strip().splitlines()[-1]);out.append(a)
 assert all(s in out[0] for s in ('CANAAN #063 PASS','TITLE PASS','END PASS','PASS Keep EARTH','PASS Use EARTH','PASS Keep HEAR','10 to 2','PASS SODOM','PASS 7 + BUILD'))
 (D/'rules-tests.txt').write_text('\n'.join(out))
def guide():
 for fn,anchors in [('Table',['Deal seven Words','Used Portions stay used','First to accept','No one can take a debt discard','Keep score','visitor','first shared match wins immediately']),('First-Turn',['You now have nine cards','Reveal the next four cards','printed cost','of just those five','Ignore the other rows','two','of 5, 6 or 7','one more Word'])]:
  s=norm(cmd('pdftotext','-layout',K/f'Hypertext-{fn}.pdf','-')).lower()
  for t in anchors:assert t.lower() in s,(fn,t)
if __name__=='__main__':
 checkfiles();guide();replays()

