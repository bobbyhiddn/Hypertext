# Hypertext · Lettering in contact

[Compare +15%](pages01/Hypertext-Lettering-15.pdf) or [compare +20%](pages01/Hypertext-Lettering-20.pdf) with the Christmas card in the first position. Landscape US Letter at actual size. Verify the two-inch ruler and the 2½ × 3½ inch trim. D keeps one title band, E separates steps, and F runs down the left column before the right. No option has been selected. The card language, scripts, citations and ordered set of three facts remain at their original size.

These are the 13 remaining Words and a new D for DISCORD. The replacement break keeps “from your hand” and “add two cards from Sheol to your hand” intact. At +20% the first and last body rows shift horizontally by ten and minus three native pixels. DISCORD E and F match the earlier Flow proof exactly. All layouts retain at least four native pixels between lines over the four-pixel horizontal neighborhood.

## Lettering

The registered inputs are original 1024 × 1536 rasters and the game records that accompany them. Every component outside each documented contact must survive exactly once. The engine moves complete masks. It verifies source case, word, role, position and coverage against the original. A contact needs at least 87% coverage and 87% Dice overlap, with at least 80% of each individual mask on the old ink. It also rejects overlaps within a run. All faces retain their own illustration and game data. No new typeface or generated artwork enters a card.

Seven Words use intact letters from their own ability. ARK also uses one local pair. On HOVER the p in “top” and the dot in “in” share four soft edge pixels at the original threshold. At red below 150 the two cores are separate. All original edge samples are retained. The dot, open space and stem are checked on native and final rasters. On DESTROYER the suspect amber mark lies outside the ability. Its outer edge, “puts”, both later instances of “from” and the low final “your” have explicit checks.

Four cards need additional source lettering. These are measured matches, not exact copies of the pixels inside a collision. The study sheets show them at full size for inspection.

* DESCEND takes y from the second “your” and the entire joined RE from the word LORE on RIGHTEOUS. The RE pair uses a uniform 1.05 registration before either gain. The nearest-sample placement preserves every one of its 387 native core samples and all 502 color and opacity samples. No tracing or separate redrawing of the two capitals. The new masks cover 547 of 606 source pixels with 90.56% Dice overlap. The combined weight by core area is 602/606. The pair extends one native row below the original. Inspect this baseline on stock.
* KEEPER uses typ from BROTHER and b from DOVE, both from their matching words. Coverage is 93.49%.
* ARK uses the g in Pages from PERFECT and T in Tower from GOOD. Coverage is 89.41%. The combined ink area is 92.21% of the original contact, the lowest of these four. Check the T on paper.
* RIGHTEOUS also uses the g in Pages from PERFECT. Its d comes from its own “add”. Coverage is 92.55%.

The three latter placements are integer translations. All four use the same edition. Body pigment quartiles and medians are recorded. The two darker-channel comparisons allow maximum differences of 10 and 15 levels across RGB respectively. Ink area may differ by up to 8%. The records in cards01 contain the actual readings, masks and coordinates. The candidate searches in search5, calibrate5, capitals5 and match_grid5 document the trials. Only the placements registered in contacts4, borrowed5 and descend5 enter a proof.

## Reproduction

The previous inputs stay frozen in the sibling folders. Use Python 3 with bytecode disabled. Run these checks here. A new pair of builds uses fresh suffixes, for example 03 and 04. The checkers read 01 and 02.

    python3 -B seal5.py --check
    python3 -B deck5.py test
    python3 -B deck5.py cards03
    diff -qr cards01 cards03
    python3 -B proof5.py 03
    diff -qr pages01 pages03
    python3 -B checks5.py
    python3 -B paper5.py

Each build holds 267 files. The replay covers 84 layouts, 2,064 learning regions, 785,050 opaque samples, 96 negative controls, original game copy and protected areas. It recovers unrounded coordinates before comparing strokes. Four-decimal positions alone produced 52 false mismatches. The PDF test verifies 32 extracted images and eight 600-pixel rulers at 300 ppi. Delivery hashes refer to the two Lettering PDFs only.

These proofs support REQ-PPAUG-046, 052 and 053. The matching playtest set and two-sheet illustrated guide also support 048 and 049. Physical legibility, the uncoached Chapter and loaded box closure remain open. No production edition is approved.
