# Hypertext • December 14 family proof

[Private kit](Hypertext-Parchment.zip) · [Open the viewer here](Parchment/START-HERE.html) · [Actual size sheet](Parchment/Print-at-home/Check-one-sheet.pdf) · [Two-sheet guide](Parchment/Print-at-home/Hypertext-Folding-Guide.pdf) · [15-sheet home deck](Paper/Hypertext-Parchment-Home.pdf)

This proof is ready for the owner's design review. The private kit contains 90 Word fronts, 30 Lot fronts, separate backs, a viewer, an inventory, instructions and the two small print documents. Extract the folder before using it. Only the PNGs in its Upload folders belong in the two Poker Decks. The separate home PDF uses landscape US Letter at actual size, with the short edge as the duplex setting. Check the two-inch ruler and cut on the front ticks.

**Check the original Lot edges.** LOT, CARD COUNT and the series footer sit outside the approximate blue safe area on the Lot fronts. A shifted cut may affect those labels or the narrow border. See [the marked comparison](edges-view.png). These lines are for inspection only. Check the actual printer proofs and hold the order if the risk is unacceptable. The Word footer is also close to the guide. Final selection, printer approval and payment remain with the owner. Paper legibility, an uncoached Chapter, fit of the two folded sheets in the full box and delivery timing remain unverified.

## What changed

The December 13 scripts and four controls supplied the gold paper, framing and original lettering. Both runs reproduced the MIGHTY, SCATTER, PELEG and SPEAK control PNGs byte for byte. In the final printer files the central panels and facts match those controls exactly. Only on Words, the outside header and footer use blank space between sections for clearance. Their ink moves in whole pixels.

The other Words use the same straight divider, left ability, two verses above the paired original languages, pronunciations, references and three facts. The divider stays straight on every card. Its position, horizontal crossbar and line breaks adapt to the content. Half of the 90 cards use the MIGHTY divider position. Long language names can use a single heading line. The ability ink is enlarged by 20%. Study lettering remains at its original size. [The measurements](Word-measurements.csv) compare original, 15% and 20% samples and the final output at 300 pixels per inch. Integer rounding can vary measured heights by a pixel.

* FLOOD keeps both four-reference lists, including the line breaks between the second and third citations. BROTHER's entire last OT line shifted left one master pixel and up two. This preserves the three dots through reduction to print size.
* FORM, SHEM and NEW needed separate checks of the two source masks at the slash in HEBREW/ARAMAIC. Their union covers the full heading. The December 13 test checks each half without counting the other's ink twice.
* SPEAK's John 8:38 and Acts 2:4 bounding boxes have only three empty master rows. Measuring the strokes directly found seven pixels of clearance on the master and five at print size. The reference remains intact. Review those two lines on the paper sample.
* Prior reviewed source corrections survive, including the extra repeated word in STONE that was excluded from the ink register and the contact splits in NAKED, MULTIPLY and DISCORD. Original artwork, costs, icons, pips, lettering and the source masters remain available.
* All 30 Lot PNGs and the Lot back came straight from the Christmas print paths. Both original backs are unchanged. The home pages embed the full-size image pixels and mask the bleed at the page boundary of each card. The guide restores six differing pixels in one PENTATEUCH detail from the original source. The text and folds stay the same.

## Verification

[Counts](checks.json) · [Print checks](Paper/verified.json) · [Lot edge measurements](lot-edges.json) · [Word overview](words-review.jpg) · [Lot overview](lots-review.jpg) · [Safety overlay](edges-view.png) · [Order steps and printer sources](Parchment/ORDER.txt)

Two clean builds matched on every exported PNG, master, position log and per-card record. There are 270 facts, 273 OT and 248 NT references, and 1,350 registered Word pip positions. The checks bind source data and registered ink to the renders. Contact sheets support visual review of the set. Small print still needs human review. The automated viewer check exercises the script for every front, back and guide toggle in Node. A graphical browser check was unavailable.

The size sheet has eight exact images. The home deck has 240 verified placements at 300 ppi with 30 measured rulers. Sheet 12 switches decks and mirrors the backs within each row. All 11 guide crops and 19 sample abilities match the source for this edition. The printer's own proof takes precedence over local guides.

For a read-only recheck here, run the following commands in this directory.

    sha256sum --quiet -c DELIVERY.sha256
    diff -qr printA printB
    python3 -B seal.py --paper

Repeat a build into a new, private sibling directory under the Hypertext deliveries folder. Copy the Python files there. Use run_words.py printA and margins.py printA, then repeat both for printB. Compare the two output folders. Next run pack.py, folded.py and paper.py. Copy Parchment/ORDER.txt into the new Parchment directory before running viewer.py. Run scale.py, warning.py and seal.py --create --paper. The sealed viewer and order documents contain no earlier layout options. Keep all earlier test output separate.

## Delivery record

Prepared under project 851b5281b2414382, model revision 29. REQ-PPAUG-059 covers the original Lots and restored parchment proofs. REQ-PPAUG-058 tracks the private order preparation and owner selection. The older Parallel files, including the separate home copy, are withdrawn. Leave the obsolete form unused. The delivered files record no upload, order, payment, layout choice or physical test.
