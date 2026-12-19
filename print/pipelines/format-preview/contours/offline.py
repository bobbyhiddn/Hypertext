"""Read-only use of package gates. Supply the Christmas package on the path first."""
from pathlib import Path
import sys,json,csv,hashlib
home=Path(__file__).resolve().parent
root=Path('/home/cap/Code/Hypertext/.worktrees/christmas-2026')
sys.path[:0]=[str(root/'package'),str(root/'scripts/pipeline')]
from hypertext.cards.stat_pip_gate import inspect_card_stat_pips
from hypertext.lots.rules import load_lot_rules
from lot_gates import check_icons,icon_fills
def main():
 rules={x['id']:x for x in load_lot_rules()}
 rows=json.loads((home.parents[1]/'christmas-2026/checks/deck.json').read_text())
 manifest={x['id']:x for x in json.loads((root/'series/2026-Q1/lots/manifest.json').read_text())['lots']}
 processed=[]
 for row in rows:
  p=root/row['source'];h=hashlib.sha256(p.read_bytes()).hexdigest();assert h==row['source_sha256']
  if not row['id']:continue
  if row['deck']=='cards':
   z=inspect_card_stat_pips(p.parents[1])
   assert z['candidate']['sha256']==h and z['passed'],(p,z.get('defects'))
   processed.append([row['label'],'pips',h,z['template']['sha256'],'pass'])
  else:
   r=rules[row['id']];recipe=manifest[row['id']]
   assert r['recipe']==recipe['recipe'] and r['name']==row['label']
   c=r['composition'];assert len(c)==recipe['cards'],(r['name'],c)
   result=check_icons(p,c)
   assert not result,(p,result)
   processed.append([row['label'],'icons',h,' '.join('%.4f'%v for v in icon_fills(p,c)),'pass'])
 assert len(processed)==120
 with open(home/'offline.csv','w') as f:
  w=csv.writer(f);w.writerow(['name','scope','input_hash','template_digest_or_ink','outcome']);w.writerows(processed)
 print('90 x 15 pips pass and 30 Lot icon bands pass. Scope excludes symbol order, spacing and text.')
if __name__=='__main__':main()
