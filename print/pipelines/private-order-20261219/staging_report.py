from cards_batch import *
def snapshot():
 D=ledger.export()
 done=[r for r in D.values() if r['status'] in OK]
 for r in done:
  need(validate_evidence(D,r['slot']) in saved.MATCHES,'evidence mismatch')
 for a in ('H','G'):
  need(all(D[k+'-'+s] in done and D[k+'-'+s]['quantity']=='1' and D[k+'-'+s]['back_from']=='Component' and D[k+'-'+s]['editor_path']==known()[a] for k in alphabet(a) for s in ('face','back')),'check '+a)
 need(all(D[k] in done for k in keys('L')),'check Lots')
 events=[json.loads(s) for s in ledger.EVENTS.read_text().splitlines()]
 backups={e['slot'] for e in events if e.get('status','').startswith('original ') and e.get('evidence','').startswith('original/') and e.get('saved_sha256') and e.get('slot','')[0] in ('W','L') and e['slot'] in keys(e['slot'][0]) and ledger.sha(ledger.HERE/e['evidence'])==e['saved_sha256']}
 need(set(keys('L')).issubset(backups),'check Lots backup')
 f=sorted(Path('.').glob('game-*.txt'))[-1]
 g=f.read_text().splitlines()
 price=g[g.index('Cost Each')+1]
 warning=next((s for s in g if 'we do not believe' in s),'Review box fit with the printer.')
 wc=sum(k in backups for k in keys('W'))
 wm=sum(D[k] in done for k in keys('W'))
 def latest(p):return sorted(Path('.').glob(p))[-1].name
 p=Path('Staging-20261219.md')
 report=f"""# Hypertext Towerfall · Private family print

[Open the private game]({GAME}) · [Check each placement](Image-checks.csv) · [Printer component list]({f}) · [Original inventory](Inventory-snapshot.md)

**{len(done)} of 223 saved images verified** as of {ledger.now()}. The editor lists **{price} per copy**. Shipping, taxes, any special packing charge and delivery date are unconfirmed. Hold the order for packing confirmation and proof review.

## Saved artwork

| Component | Confirmed | Printer checks |
| --- | ---: | --- |
| [Hebrew letters]({known()['H']}) | 44 of 44 | [22 letters]({latest('Hebrew-read-*.txt')}), Aleph to Tav. One of each, with its own back. |
| [Greek letters]({known()['G']}) | 48 of 48 | [24 letters]({latest('Greek-read-*.txt')}), Alpha to Omega. One of each, with its own back. |
| [Lots]({D['L-back']['editor_path']}) | 31 of 31 | [30 fronts and the shared back]({latest('L-deck-*.txt')}) are byte-for-byte matches. All need new proofs. |
| [Words]({D['W-back']['editor_path']}) | {wm} of 91 | [90 cards and a shared back]({latest('W-deck-*.txt')}). {wc} of 91 originals backed up. |
| [Blue Small Stout Box]({box_url}) | 2 of 2 | One outer box, lid and base. |
| [Blue Small Stout Tarot Insert]({INSERT}) | 1 of 1 | One fitted tray. [Original green artwork](original/Insert-outside-c90583cfca956fe9.png) retained. |
| [Tarot Folio Set]({D['Learn-face']['editor_path']}) | 4 of 4 | First Chapter and At the Table. Individual backs already rotated for the printer. |
| [Bullseye Chit]({D['Rings-face']['editor_path']}) | 2 of 2 | One punchout with the two wreaths and center arrow. The same design on both sides. |

Both alphabet sets still display as Untitled Medium Circle Chit Set. The links above open their separate printer records. Each deck uses All Cards and Deck backs. The count includes only full images retrieved from the editor and compared with the blue kit. The [activity log](evidence.jsonl) records each save and comparison. Previous artwork is in [original](original/) and verified replacements are in [reopened](reopened/).

## Before ordering

1. **Confirm packing.** The printer warns that the components may not fit the Small Stout Box and suggests Medium Pro. The chosen outer box still holds the blue Tarot insert. Unpunched 5¼ × 3¼ inch boards exceed its 4¾ × 2¾ inch opening. Confirm how the printer will pack these boards, whether there is a surcharge, and the delivery estimate. Check the actual fit after punching.
2. **Check the extra empty Poker Folio Set** in the printer list. It was present at inventory with a proof warning. The two full-size guides use Tarot Folio. Confirm whether the empty set blocks checkout or affects cost.
3. **Review proofs before approving.** The original Lot headings, CARD COUNT and bottom labels extend outside the safety line. A shifted cut may clip them. Check every Lot, both deck backs, Word footers and FLOOD text. Inspect guide folds, tray opening, box edges, letter pairs, Sigma, Hebrew final forms and wreath cuts. File matches do not establish safe trimming.
4. **Approve only after review.** You decide whether to accept any printing risk and place the private one-copy order. Confirm the final total and delivery dates first.
"""
 if len(done)==223 and list(Path('.').glob('order-read-*.json')) and list(Path('.').glob('set-backs-*.json')):
  from final_summary import make_text
  need(wc==wm==91 and len(backups)==122,'verify all original deck images')
  report=report.split('## Before ordering')[0]+make_text(D,f,g)
  report=report.replace('Hold the order for packing confirmation and proof review.', 'Review the proofs and packing warning before ordering.')
 tmp=p.with_suffix('.new')
 tmp.write_text(report)
 tmp.replace(p)
 print('report',len(done),'Word backups',wc,'Word matches',wm,price,warning)
if __name__=='__main__':snapshot()
