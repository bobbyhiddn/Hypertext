"""Attach final editor checks to the ongoing image ledger after the last live read."""
from pathlib import Path
from collections import Counter
from datetime import datetime
import json
from cards_batch import OK,keys,alphabet,known,ledger,need,GAME,INSERT,validate_evidence,saved

def latest(pattern):
 p=sorted(Path('.').glob(pattern))
 need(p,'missing '+pattern)
 return p[-1]
def make_text(D,gamefile,rows):
 need(len(D)==223 and all(r['status'] in OK for r in D.values()),'finish proof preparation')
 statuses=Counter(validate_evidence(D,k) for k in D)
 need(sum(statuses[k] for k in saved.MATCHES)==223,'mismatched evidence')
 need(len({v['expected'] for v in D.values()})==222 and D['Rings-face']['expected']==D['Rings-back']['expected'],'source count')
 need(D['W-back']['digest']!=D['L-back']['digest'],'two different backs')
 checked={k for k in D if D[k]['proof'] in ('Needs to be proofed.','needs proof')}
 need(len(checked)==223,'check printer proof status')
 f=latest('order-read-*.json')
 order=json.loads(f.read_text())
 extra=latest('other-read-*.json')
 parts=json.loads(extra.read_text())
 old=parts['poker_folio']
 need(order['game']==parts['game']==GAME and {r['editor_path'] for r in D.values()}|{old}==set(order['links']) and len(order['links'])==9,'check last known inventory')
 need(len(parts['checks'])==4 and sum(v[2] for v in parts['checks'])==9,'verify other parts')
 need(any('0 total poker folios' in str(v).lower() for v in parts['editor']),'check old folio count')
 priv=latest('private-chrome-*.txt')
 need('Publish offered' in priv.read_text(),'private editor check')
 for a in ('W','L'):
  ls=latest(a+'-deck-*.txt').read_text().splitlines()
  need(ls[0]==D[a+'-back']['editor_path'] and len(ls)==len(keys(a))+3 and all((k+' '+D[k]['editor_name']+' | Needs to be proofed.') in ls for k in keys(a)),'review current deck '+a)
 for a,name in [('H','Hebrew'),('G','Greek')]:
  ls=latest(name+'-read-*.txt').read_text().splitlines()
  need(ls[0]==known()[a] and all(D[c+'-face']['editor_name'] in ls for c in alphabet(a)) and len(ls)==len(alphabet(a))+5,'check live '+a)
  for c in alphabet(a):
   for side in ('face','back'):
    row=D[c+'-'+side]
    need(row['editor_path']==known()[a] and row['editor_name']==D[c+'-face']['editor_name'] and Path(row['expected']).name.startswith(c+'-') and row['quantity']=='1' and row['back_from']=='Component','check letter pair')
 events=[json.loads(s) for s in ledger.EVENTS.read_text().splitlines()]
 archives={e['slot'] for e in events if e.get('status','').startswith('original ') and e.get('evidence','').startswith('original/') and ledger.sha(ledger.HERE/e['evidence'])==e.get('saved_sha256')}
 need(set(keys('L')+keys('W')+['Insert-outside'])<=archives,'preserve prior images')
 for k,r in D.items():
  matches=[e for e in events if e['slot']==k and e.get('status')==r['status'] and e.get('saved_sha256')==r['saved_sha256'] and e.get('source')==r['editor_path'] and e.get('editor_name')==r['editor_name'] and e.get('field')==r['field']]
  need(matches and r['quantity']=='1' and r['evidence'].startswith('reopened/'),'saved record '+k)
 last=max(datetime.fromisoformat(e['time']) for e in events if e.get('status') in OK)
 need(last<=datetime.fromisoformat(order['time']) and last<=datetime.fromisoformat(priv.read_text().splitlines()[1]),'reopen after all saves')
 value=lambda label:rows[rows.index(label)+1]
 notices=latest('editor-notices-*.json')
 warnings=json.loads(notices.read_text())
 backfile=latest('set-backs-*.json')
 groups=json.loads(backfile.read_text())['components']
 need(len(groups)==4 and all(v['same_preview_as']==[k.replace('-face','-back')] for k,v in groups.items()),'check set backs')
 need(any('Poker Folio Set' in n[-1] and 'proof' in n[-1] for n in warnings['notices']),'check folio warning')
 need([x[-1] for x in order['editor'] if x[1]=='spin button']==['1']*9,'game quantities')
 price=value('Cost Each')
 size=value('Dimensions')
 weight=value('Weight')
 suggestion=value('Suggested Box')
 need(any('we do not believe' in n for n in rows),'review latest warning')
 return f"""## Final editor check

[View downloaded artwork and open the individual components](Hypertext-Saved-Artwork.pdf) · [Final game list]({f}) · [Box, insert, guides and punchouts]({extra}) · [Visibility]({priv})

The private game has **eight populated components** and one [old empty Poker Folio Set]({old}). It shows {price} for one copy, {weight} and {size}. All 223 image fields are awaiting your proof review. The 222 print PNGs cover 223 fields because the Bullseye uses the same file twice. {statuses['identical file']} downloads matched byte for byte. The other {statuses['identical pixels']} matched at full size, including every color and transparency value and the embedded color profile. There were no outstanding image mismatches. The original 122 deck images and the green insert are preserved.

The [live editor warnings]({notices}) include the [four set backs]({backfile}). The previews repeat Aleph, Alpha, First Chapter and the Bullseye reverse. The printer still asks to proof them. Every actual member uses its own back. No additional images are missing. The [printer describes how set backs work](https://help.thegamecrafter.com/article/499-creating-component-sets).

## Before ordering

1. **Start with the Lots.** Check the headings, CARD COUNT and bottom series labels on all 30 original faces. They extend beyond the blue safety line. A shifted cut could clip them. Hold approval if that risk is unacceptable. On FLOOD the series line sits close to the safety boundary. Check every Word footer and both shared backs against the [printer's proof overlays](https://help.thegamecrafter.com/article/689-how-to-proof-your-images).
2. **Check the folds and cuts.** The blue First Chapter and green At the Table backs already have the 180° turn. Read 01–04 and flip to 05–08. Check the wrap edges, corners, slits, ribbon gap and bleed. Review Hebrew final forms and both forms of Sigma. Verify the two wreath rims and the arrow. Check the physical fit and lid after punching.
3. **Keep the blue tray inside the Small Stout Box.** The editor suggests {suggestion}. Unpunched boards measure 5¼ × 3¼ inches, half an inch too large in both directions for the 4¾ × 2¾ inch opening. [The printer packs overflow beside the game box](https://help.thegamecrafter.com/article/43-will-these-parts-fit-into-this-box) and postage may increase. The alphabet sets are separate in the editor. [Matching pieces can share a print sheet](https://help.thegamecrafter.com/article/499-creating-component-sets). Check all three punchout types on arrival.
4. **Finish privately.** The old Poker Folio has zero members and a back proof warning. If it remains after proofing the printed parts, [ask printer support](https://help.thegamecrafter.com/article/14-contact-tgc) how to clear it. Both printed guides are already in the Tarot set. Use Proof or Proof All in each populated component. Accept only the proofs and any risk terms you agree with. Then [check one copy in the cart](https://help.thegamecrafter.com/article/429-how-to-order-your-game), including postage, tax and any other charges. The [estimated ship date](https://help.thegamecrafter.com/article/94-production-queues) is when production should finish. No arrival date is confirmed.
"""

