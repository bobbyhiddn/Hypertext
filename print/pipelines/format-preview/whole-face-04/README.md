# Hypertext full-card rehearsal

**The 15% plan is ready for a single rendering trial if authorized.** This folder contains offline checks and the input requests. No new face has been rendered. Keep the original comparison, Christmas kit and two-sheet proof intact. The measured forecasts still leave 16 Words on hold. CHORUS lacks a separator on the original. All 30 Lots need the revised ribbon folds tested on actual faces.

## What the files show

[The audit](audit.csv) lists both sizes for every face. The first six are MIGHTY, SCATTER, CHORUS, CONFUSE, NAKED and CREATION. The remaining rows cover the full set. There are 120 complete requests at 15% and 118 at 20%. At 20% REMEMBER is three native rows short and NAKED is one short. Those two entries record the refusal without an image request. The other 238 entries contain no rendering result or fit approval.

The full check is in requests. The authoritative index is [requests/index.json](requests/index.json). The pilots-03 requests for the six difficult cards match the final files byte for byte. The earlier pilots were engineering checks and are superseded. Each body.json contains the private original PNG and template PNG, their labels and the final text. Keep these files local. No earlier study or standard renderer should be used as an extra instruction layer.

All 20 Word template cells passed their package checks. In this edition, the template is 848 × 1264 and the current Word is 1024 × 1536. The original card sets exact art and positions. The approved cell verifies structure and treatments. Each eligible Word request re-ran the package ranking against the final text. The retired example stayed excluded. The request retains all 15 filled and empty states. An independent run of the nonpainting gate covered 90 Words twice, including cost and rarity. The 31 legacy game names were normalized only in the existing schema-check copies. Both recipes and the original prompt remain linked. All 18 TITLE warnings remain visible. Four older art descriptions disagree with the paintings. No historical painting prompt is sent as an instruction.

The Lot packet uses its own reviewed v002 composition and exact printed copy, including the wording from the current CREATION and REVELATION faces. There is no inherited picture slot, second design brief, arbitrary example, obsolete Page reward or reversed Portion value. Visitors come first. The check covers 170 slots, 319 outline checks and 139 original plus signs of the 140 required. For CHORUS the request restores the missing fifth sign between slots 4 and 5. CREATION retains two blank slots with one PAIR brace under positions 6 and 7.

The original Word wrapper would have frozen the position of every element. The Lot path could have appended a second instruction to create a new card. The older measurement guide for Lots also referred to Word artwork and stat positions. The offline package builds and reads back its own final five parts. The full negative grammar is retained. A free-form edit, extra image, model substitution or appended instruction invalidates the linkage. See [the local package contract](../whole-face-01/review/operator_review/ppaug-046-offline/REHEARSAL.md).

## Remaining risk

The existing return screen compares fixed regions pixel for pixel. The standard decoder can stretch the older 1696 × 2528 image. This adapter rejects that size. A 1664 × 2496 PNG has exactly the correct aspect ratio. Its uniform reduction can still change individual pixels.

The [sensitivity check](fixed_control.csv) used a 128 × 128 corner of each original in memory. It enlarged the crop uniformly to 208 × 208 by two common methods and reduced it using the package's Lanczos filter. To avoid edge effects it measured only the central 112 × 112 pixels. All 120 crops changed by both methods. With Lanczos both ways the median was 6,951 changed pixels out of 12,544. This is a sampling test. It does not predict a particular model response or prove exact preservation impossible. It does explain why a whole deck should wait for one exact test. No tolerance was relaxed.

Start with MIGHTY at 15% only. Its [request record](requests/w003-15/request.json) binds the final body, whose SHA-256 begins efdcae5b02dc296a. A future authorized trial must preserve all printed content, lettering and the original artwork. Check four lines, intact strokes and the LORE threshold, and filled counts 3, 4, 4. Inspect original response bytes, final normalized bytes, all fixed pixels, body size, typography, exact text, automated quality and then the human comparison. Stop at the first failure. No retry or expansion to other cards follows from this rehearsal. A capture must come from an authorized full-image run with the exact two references. No copy-paste repair, glyph reconstruction or substitute lettering is acceptable.

## Verification

The isolated review checkout is whole-face-01/review, branch review/ppaug-046-offline, commit c0cce295 above caf961ee. Only six new files were committed. The original Christmas checkout stayed at bdcf901f. No call to a model, signing, publication, order or printing was part of this work.

* [Body verification](body-check.log) checked all 238 distinct complete bodies, both refusals, source and print records and 19 guide abilities. [Guide verification](guide.log) repeated all 122 source and print pairs including both backs, 240 measurements, 11 PDF image stream matches, 32 panels, 167 rule and layout anchors, five deliberately bad cases and all 29 findings. The measurements match the Christmas originals only.
* [Branch tests](suite.log) passed 346 tests and 60 subtests. The older comparison against historical candidates was skipped because its separate evidence archive is unavailable locally. The signing test was excluded. The three warnings concern the existing print processor's use of Pillow getdata. The current template manifest and assets passed.
* [Rejection checks](verification.log) cover 238 unchanged images, two space deficits and 68 additional negative cases, including changed settings, copy, reference order, fallback and provenance. The first large run stopped at the shell timeout. It produced no final receipts. The three complete batches in rejections-0 through rejections-2 replace that partial log. The [separate command checks](isolated.log) also rejected unsupported switches, unchanged Word and Lot controls and altered metadata in the v3 inspector. Test fixtures contain no new artwork and grant no approval.
* REQ-PPAUG-046, 048 and 049 remain in progress. Match the illustrated folding guide to the eventual final faces again before private-hand reading, an uncoached Chapter and closure of the loaded box with both folded sheets and all usual contents on the intended stock. None of those physical checks has been observed.

## Check again

From this directory, run the following read-only checks first.

```bash
sha256sum --quiet -c SHA256SUMS
python3 -B verify.py
(cd ../whole-face-01/review && sha256sum --quiet -c ../../whole-face-04/review.sha256)
```

The attached shell environment points to the local checkout and keeps temporary outputs here. The existing review inputs must remain frozen. Repeat the command-line rehearsals only to a fresh sibling directory. Keep long runs in smaller pieces. The earlier partial log and older pilot directories are retained solely for traceability.
