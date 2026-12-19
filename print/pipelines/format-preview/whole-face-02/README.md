# Hypertext • Reading scale, 12 December 2026

**Try 15% for the next complete faces.** The aim is to enlarge the ability text and heading on Words and the two rewards and diagram lettering on Lots. Keep the Christmas trim, original lettering, relative weights, color, emphasis, art, rules and all marks. The measurements support a full-card trial. They do not establish readability in a player's hand.

Open **Hypertext-Reading-Scale.pdf** for two US Letter pages. At 100% the rule is two inches long. The five cards are the original Christmas prints at 2½ × 3½ inches. The separate strips enlarge intact pixels at 115% or 120%, keeping the existing breaks. A strip shows reading size only. The bars on page two show line widths, with no attempt to separate touching ink. All 17 images were extracted from the PDF and compared in RGB to the correct Christmas trim or rectangle. Both pages were rendered and inspected. Page labels use the guide's type. All card lettering comes from the cards themselves.

**Hypertext-Fit.csv** has one row for each of 90 Words and 30 Lots. Each row includes its original source and print hashes. The two backs are checked separately in inspection-02/inspection.json. Word rows and sign clearances are in native source pixels. Ribbon dimensions use the 300 ppi print frame. A negative number means a shortage. The hold column singles out 17 problems at 15%. Every face still needs a complete visual and physical check.

## Reading the table

* At 15%, 74 Words have space measured with intact lettering. The 16 estimates in words.json protect ambiguous ink on both sides of a possible break and preserve every word. These need an independent, clean source or an exact full-card solution. No cut through joined ink, inferred dot or replacement font qualifies. MIGHTY and SCATTER have 12 and 46 rows of estimated room left.
* CONFUSE and NAKED need four lines. At 15% they need 58 of 59 and 59 of 64 available rows respectively. The plans count only specific clear bands outside the artwork. A second calculation checks opposing contours with horizontal allowance and four rows of air. A one-row reserve leaves little tolerance. At 20% a different wrap on CONFUSE saves a little height, NAKED falls one row short and REMEMBER falls three short. The three-line REMEMBER plan has two rows to spare at 15%. All 15 stat circles and their fills stay fixed.
* The 16 specific Word holds are MIGHTY, SCATTER, CONFUSE, NAME, DESCEND, KEEPER, ARK, NAKED, RIGHTEOUS, MESSENGER, REDEEMER, HOVER, DESTROYER, DOVE, ONE and PERFECT. See ancestors.json for earlier files and spans_review.py for disputed components. The older files examined offered no verified replacement. On HOVER the dot still needs attribution. The outlines and zone images here are inspection aids only.
* All Lots need a change to the reward ribbon. A 552-pixel field with a 14-pixel notch in a 624-pixel span at 15% leaves eight navy pixels on each side. The 20% model leaves six and nearly loses the notch. Both retain the two rewards. The 25 individual rows and five grouped rows were checked against their own boundaries. WISDOM clears its signs by eight pixels at 15% and five at 20%. CREATION moves the diagram up 11 source pixels at 15% with the brace under slots 6 and 7. There are nine rows on either side of PAIR.
* CHORUS has a separate hold. There are 139 of 140 expected plus signs across 170 slots. The gap between slots 4 and 5 on CHORUS is only four pixels. The 15% plan reserves 32 pixels for a 16-pixel plus with eight pixels on each side, centered at x 649. The sign is still absent in the original. Sign gaps in the CSV describe planned positions. No image has been patched.

## Evidence and limits

The 240 offline plans in inspection-01 and inspection-02 agree byte for byte. Each plan binds its exact source, print, reference order, content, art, stat counts or Lot pattern, positive and negative instructions and numeric limits. The independent review branch review/ppaug-046-offline in whole-face-01/review includes efb36839. It rejects mismatched inputs and fallback returns. The Word screen leaves stamping off. A successful metadata or shape check cannot authenticate lettering. The existing Lot path does not yet carry this complete contract. All candidates require separate review. The regular generation path can paint, stamp or change records and is outside this study. No new cards have been generated.

The 219 passing tests include the new rejection cases, with 52 passing subtests. Two signing or watermark cases were excluded and three warnings reported. The two-sheet guide in illustrated/fold-02 matches the Christmas sources across 11 illustrations, 19 example records and all 32 panels. See guide-match.json for this check and the 29 linked findings. Recheck the book against any new edition before the printed private-hand test, one uncoached Chapter and a loaded-box closure test with both folded sheets and normal contents on the intended stock. All three results remain open.

## Recheck from this directory

Use the frozen edition in the adjacent whole-face-01 review checkout. Leave its freeze script and the one-time draft adjustment recheck.py alone. The two inspection trees are retained for comparison. A fresh export needs a new output directory. The local runtime and fonts are recorded in suite.sh.

```
sha256sum -c --quiet SHA256SUMS
diff -qr inspection-01 inspection-02
python3 -B make_index.py
python3 -B report.py
python3 -B edition_check.py
python3 -B verify_scale.py
bash suite.sh
```

The measurement sources are word_limits.py and lot_limits.py. The page sources are build_paper.py and proof-body.txt, followed by reading.py. The report regenerates the CSV from the measured files and verifies the pinned index for both sizes. The earlier study using substitute type is withdrawn. Its line widths provide no evidence about the original lettering.

Tracks REQ-PPAUG-046, 048 and 049. No card or book in this study is approved for manufacture.
