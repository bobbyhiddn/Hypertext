"""Run after press.py, with every source still present."""
from evidence import *
# A finding may remain open even when its panel teaches the intended rule.
annotations="""I-16|In this example|Paper|CANAAN isolates the reader’s task. A reader must still identify actors on MIGHTY and SCATTER privately.
-|*|Paper|Both sides must be checked after cutting. All six proofs use the September fit and the two original backs.
I-05 II-02 II-10 II-13|top right~Rare 1 −2~filled dots~SODOM|Paper|Check cost and all three pip rows as well as trivia contrast on paper.
-|*|Paper|Sixteen layers plus folds. No paper weight or fit inferred from plan dimensions.
-|*|Design|The six full decks keep the original trim and learning type. Compare the action, learning text and same-edition letter matches in private. A digital fit leaves reading open.
I-05 I-15 II-02|Neither activates now~saved Letter~0 Letters|Replay|Pass then spend a saved Letter, or use the reveal and skip the bonus draw.
I-02 I-11 I-14 II-03|5, 6 or 7~TITLE KEEPER~all five on Pentateuch~Visitor first|Replay|The active Lot sets the count. See the final TITLE slot and the five-card late deal.
I-07 II-03|Spend on later turns~once per Chapter|Replay|Use a visible per-person tally per Portion. Owner and visitor differ. Moving the Lot clears the tally for everyone.
I-09 I-10 I-13|VERB~only VERB~your Portion|Observe|A missing VERB can change the choice. Record waits for a VERB or NOUN without changing deck counts.
I-08 II-06 II-08|say its name~next seat~claims it|Replay|Clockwise offer even on the final discard. Track used and owed separately.
II-06 II-07|Discard one if able~after the offer|Replay|Keep the normal discard. No discard means no offer. Compare the controlled one-Word trial.
I-10 I-12 I-14|Pass, keep BUILD~cost 3 points~Four in hand|Replay|Keep a missing type. Drop an expensive spare. Unknown top cards can change the outcome.
I-06 I-07 I-10|plus all its costs~Pay no costs~even with a Rare|Replay|Only activation charges rarity costs.
II-05|both NOUNs on Hymnal|Replay|Two substitutions fail. One natural TITLE and one declared NAME work.
I-04|seven private Words|Rules|Seven at the start. Keep the teaching hand separate.
II-13 II-14|bottom of the Tower~bottom|Reference|PLANT looks at the top two. On a hit take one with CONTEXT 4+ and put the other on the bottom. TILLER takes the bottom and may return one there. METHUSELAH looks at the bottom three, takes one and shuffles.
II-14|FLOOD sends all hands|Observe|Everyone discards, everyone draws one, activator draws four more. Observe comfort after a reversal.
II-14|shortfall to four|Reference|FILLED draws first. MESSENGER names first, reveals three and takes zero to two matches.
I-16 II-10|You draw two~They choose|Replay|Only CANAAN here leaves the shown Word in hand. MIGHTY lets the target choose the discard.
II-10 II-11|4 LORE each~22 total CONTEXT|Reference|Each Word versus one Page. ARK first filters Sheol by shared types. DEEP considers only the bottom three, takes up to two with 4+ LORE each and discards the others.
I-15 II-09 II-14|Leave it on top~optional~Draw one either way|Reference|ELDER may move the top before its draw. STRANGER looks at five, taking a type absent from your Portion. HEAR adds then looks.
II-13|just those five|Replay|Spend one Word and one Letter from hand. Choose only among the five, bury one, then finish. End is separate.
I-12 II-04|Never spend a Wreath~Each Wreath 2|Replay|Wreaths give points. New Portion Letters can be saved or used on later turns.
I-13|banah and oikodomeo|Observe|Try the verse prompt. Inspect the script and three facts per Word in each layout.
I-04 I-08 II-06|Read across~Offer it~Clear only owed|Observe|Use a pencil and wait until all offers resolve. Count prompts during an uncoached Chapter.
II-04 II-07 II-08|Page you kept~one last Record~Page + Record 10|Replay|Grace may award the first Page. Seat 2 scores ten against two. The September record leaves Grace unconfirmed.
II-02 II-04 II-16|Glorious 2 −3~8 + 6 + 2 − 2 = 14~First shared match wins|Exception|Use printed penalties. The digital empty-hand tiebreak diverges from the table rule.
I-05 I-14|draw one more~Keep EARTH|Observe|Retain both Words on a pass. Track repeated short hands and actual minutes.
I-02 I-03 II-08|Quick 3 Chapters~Shuffle 90 Words~Seat 3 also gets Grace|Observe|Keep one shared Tower and comeback opportunities. Ask every player what they would keep.""".splitlines()
def findings(data):
 inputs=list(csv.DictReader((COV/'Hypertext-Findings.csv').open(encoding='utf-8-sig')))
 assert len(annotations)==len(inputs)==29
 rows=[]
 for n,(source,review) in enumerate(zip(inputs,annotations),1):
  ids,anchors,category,conclusion=review.split('|')
  assert source['ID']=='F%02d'%n
  if ids!='-':
   assert len(ids.split())==len(anchors.split('~'))
   for panel,t in zip(ids.split(),anchors.split('~')):
    assert t.casefold() in data[panel].casefold(),(n,panel,t)
  rows.append([source['ID'],source['Player observation or request'],ids,category,conclusion,source['Next check'],
   'Original and proof print sizes • Paper open' if ids=='-' else
   'Printed anchors checked • '+ids])
 return rows
if __name__=='__main__':
 result=findings(panels)
 with (D/'review.csv').open('w',newline='',encoding='utf-8-sig') as f:
  wr=csv.writer(f);wr.writerow(['Finding','Question','Guide 03','Evidence','Decision or remaining issue','Physical or follow-up check','Proof 03 check']);wr.writerows(result)
 print('All 29 findings reviewed.')

