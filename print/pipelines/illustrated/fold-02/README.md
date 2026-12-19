# Hypertext · The folding guide

[Open the four printable sides](Hypertext-The-Folding-Guide.pdf) · [Playtest decisions](review.csv) · [Card wording](abilities.csv)

Family proof 02 uses the Christmas Babel Alpha masters. It supersedes the first folding layout for testing. The blue packet teaches a Chapter. Keep the green packet open for decisions and scoring. Both lie flat to read. The 32 panels follow normal row order. Turn each whole sheet over like a landscape book to reach panels 09–16.

## Assembly

1. US Letter landscape. Select actual size (100%), two-sided, flip on short edge. Pages 1 and 2 belong together, then 3 and 4. Check each line measures 2 in (50.8 mm) between its outer ticks. Hold each sheet to light and check the reverse. If the pages drift, resolve that at the printer before trimming.
2. Trim from the front between the four pairs of outer crop marks. The sheet should measure 9½ × 6¾ inches. With the cover up, take the bottom row behind the top at the side ticks. The two backs meet inside.
3. Fold the strip in quarters at the top ticks in a zigzag. Seen from the front, the first crease points toward you, the second away, the last toward you. The cover should be on the outside and panel 04 on the other side. Repeat for the second packet.
4. Each folded sheet measures 2⅜ × 3⅜ inches in plan, ⅛ inch less in each dimension than the cards. At 8 layers each this adds 16 layers of paper plus bends. Stock thickness, folds, misregistration, sleeves and the usual contents affect closure. Do not force the lid.

## Finding a rule

The glossary is distributed with the examples so a reader can use a term where it first matters.

| Term | Panel and ruling |
| --- | --- |
| Chapter, Lot, Page | I 02–03, 07 and 11. A round, its recipe, and a face-up shared match. The active recipe decides whether 5, 6 or 7 are needed. |
| Tower, Sheol, Resolve | I 03 and 06, II 09 and 13. Draw pile, face-up discards, and the temporary area for the activated Word and printed payment. Those cards stay out of reach until completion. |
| Portion, owner, visitor, Letter | I 03 and 07, II 03. The dealt personal Lot. Its holder gets the second value when recording it. Anyone else gets the first. Only the player recording earns Letters. Each person may use each Portion once per Chapter. A moved or exchanged Portion starts fresh for all. Spend newly recorded Letters on later turns or keep them for scoring. |
| Reveal, draw activation, hand activation | I 05–06 and 15, II 02. The first costs no Letter. From hand each activation takes a Letter. Pay printed and written costs in both cases. A pass is complete after taking the revealed Word and the extra draw. |
| Record, groups and TITLE | I 07 and 11, II 03 and 05. Show the exact set, declare at most one substitution and check each slot. The two distinct groups on Assembly need different types. ANY has no restriction. |
| End, Redeem, debt | I 08, II 06. Only another player’s End discard is offered. A claimant pays before their next Reveal and remains marked used. |
| Grace, Wreath, held cost | II 02, 04, 07–08. Record only for each other seat. Both Wreaths are bonuses. Held costs apply to the remaining hand. Count only surviving Pages. |
| LORE, CONTEXT, COMPLEXITY | II 10–11. Use filled pips on the requested row. Check each candidate or a single Page total as the Word directs. |
| Waiting Word, sealed Page | II 11–12. COVENANT waits for the next Page, including a rival’s, and permits one activation in place. Whole-Page costs remove the points. |
| Used Chapters, Matthias | II 15–16. Retire the shared Lot after scoring. Only tied leaders play again. The first shared match ends the game. |

## Edition decisions

The reference embeds the complete rules from the Christmas source at bdcf901f. The Table and First Turn sheets agree on values, the two reveal choices, the lock on Letters, Grace, scoring and first-match victory. Deal the Lots before hands in this guide, following the rules source. The old Table reverses these independent deals. The 30 printed Lots and all 90 ability texts remain in the separate searchable reference. Design notes about the creation of abilities and statistical rating rubrics are outside the playing instructions.

The game at c23a33e confirms the constructed choices in the examples. Its tiebreak can score an empty hand before a shared match. Follow II 16 at the table. Its Lot selection can allow a former shared Lot as a Portion, while the printed reset sets it aside. Use the printed reset. On exhaustion the engine may refill ahead of a multi-card look. The guide follows the printed draw rule. None of the simulated hands establish what a player held at the recorded table. Whether Grace occurred in September is unknown.

## Verification and open evidence

Run `bash verify.sh` here with the original local inputs. The evidence includes extracted type positions on every side, exact image streams, 167 panel checks, five deliberately altered cases, complete reference comparison, the archived playtest tests and game checks. See [press geometry](press.json), [replays](rules-tests.txt), and the [29-row crosswalk](review.csv). Each numbered rule and outcome was also read on the four rendered sides. Body text uses the existing guide’s 11½ point Liberation Serif. Table labels use 11 point. The eleven illustrations and icons are native crops. Cover scenes resolve to about 201 pixels per inch and interior scenes to 417. No rule depends on reading miniature card text.

REQ-PPAUG-046, 048 and 049 stay open. The separate [observer sheet](../../christmas-2026/checks/playtest-review/coverage/Hypertext-Table-Test.pdf) stays outside the box. Record actual-size private reading, one uncoached Chapter, and closure with the complete game and both folded sheets on intended stock when the matched cards are ready. Do not count layout clearance, replays or a screen review as physical results.

