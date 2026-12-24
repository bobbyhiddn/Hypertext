"""Map the 29 observed problems to the first fold proof, with explicit open checks."""
from source import *
import re,csv,ast
root=base.parents[1];kit=root/'christmas-2026'
book=root/'illustrated/fold-01'
rows=[r.split('|')[1:4] for r in (kit/'Playtest-review.md').read_text().splitlines() if re.match(r'^\| (\d|Dec)',r)]
pages=ast.literal_eval(ast.parse((book/'content.py').read_text()).body[0].value)
assert len(pages)==4 and all(len(p)==8 for p in pages)
panels={('I' if i<2 else 'II')+'-'+str(j+1+8*(i%2)).zfill(2):p[0] for i,side in enumerate(pages) for j,p in enumerate(side)}
checks=[
('','paper','Mighty and Scatter cross the frame at both gains. Record private reading at normal distance.'),
('','master and paper','122 masters match the refit. Check actual cut and border.'),
('II-03 II-10','paper','Sodom cost and Mighty dots. Check the lower study line and glare.'),
('','stock','Finished weight, stack and box closure need the real materials.'),
('','study','Compare the 120 layout results. Resolve the 52 open at +15% and five more at +20%.'),
('I-05 II-02','teach','Show both Reveal branches. No third draw. Keep activation costs distinct.'),
('I-07 I-11 II-06','strengthen','Give the five-icon example and a visible Portion payment. Distinguish a Page from a visit.'),
('I-07 II-04 II-06','strengthen','Show payouts for both visitor and owner, one use per player per Portion. Check trade, replacement and timing.'),
('I-09 I-10','table','Track actual stalls while waiting for a type. Keep the worked VERB.'),
('I-08 II-08','table','Make the End announcement audible. Test eligibility, payment before Reveal and clockwise order.'),
('I-08 II-08','replay','Keep normal End and offer. Check the last card before Grace.'),
('I-09 I-12 II-07','strengthen','Explain why BUILD is kept and GRACE discarded. Give a short decision rule.'),
('I-06 I-07 II-03','teach','Costs apply when activating. Recording has no activation cost.'),
('I-15','replay','Check one wild plus one literal TITLE against Pentateuch and two substitutions against Hymnal.'),
('I-04','teach','Seven private Words per player.'),
('II-09 II-10','strengthen','Use top and bottom wording. Check PLANT, TILLER and METHUSELAH against the reference.'),
('II-09','reference and table','Verify FLOOD order. Observe comfort after a reversal.'),
('II-09','reference','Verify FILLED and MESSENGER sequences in the card reference.'),
('I-13 I-14','correct','Make clear the other player keeps the shown card in this example. CANAAN activator draws two. Verify MIGHTY selection.'),
('II-10 II-11','strengthen','Distinguish per-Word and whole-Page totals and Chapter types in Sheol. Cite a worked threshold.'),
('II-09','strengthen','Check optional steps, exclusions and order with ELDER, STRANGER and HEAR.'),
('I-06 II-09','strengthen','Worked SODOM must use only the five, take up to three, then bury a hand card. End is separate.'),
('I-07 II-07','teach','Separate Wreath points from spendable Letters.'),
('I-10','discovery','Leave room for language and verse discovery. Keep the full study content.'),
('II-02 II-04','table','Record prompts per stage and check one Chapter without coaching.'),
('II-05 II-06 II-07 II-13','teach','Only surviving Pages score. Grace permits Record only. Test both Wreaths.'),
('II-07 II-13 II-16','replay','Check 1/1/2/3 held penalties, saved Letters and sudden victory on the first shared match.'),
('I-05 II-02','table','Keep two on the pass. Time a real Chapter and track repeated short hands.'),
('I-02 I-16','table','Confirm Quick length and common Tower. Ask what each player would keep.')]
assert len(checks)==len(rows)==29
with (out/'fold-01-review.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['item','time','observation','relevant panels','panel titles','review','remaining check'])
 for i,((time,obs,_),(ids,review,note)) in enumerate(zip(rows,checks,strict=True)):
  w.writerow([i+1,time.strip(),obs.strip(),ids,' / '.join(panels[x] for x in ids.split()),review,note])
files=[kit/f for f in ['Playtest-review.md','Hypertext-Reference.html','Hypertext-First-Turn.pdf','Hypertext-Table.pdf','checks/deck.json']]+[book/f for f in ['content.py','layout.py','Hypertext-Deck-Box-Proof.pdf']]
(out/'fold-01-inputs.sha256').write_text(''.join(sha256(q.read_bytes()).hexdigest()+'  '+str(q)+'\n' for q in files))
print('Mapped',len(rows),'findings against',len(panels),'panels. First pass only.')
