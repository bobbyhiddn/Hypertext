# Hypertext | Fit and spacing

Use pages01/Hypertext-Fit-15.pdf and pages01/Hypertext-Fit-20.pdf. Both compare the Christmas print and three alternatives for REMEMBER, NAKED, CHORUS and CREATION. See box-02/print03 for SCATTER, MIGHTY, STONE and PENTATEUCH. No layout has been selected.

On Words compare D with a title band over a continuous instruction, E with the action above its next step and F with two columns read left to right. On Lots compare a single ribbon, stacked rewards and separate columns. The gain applies to Word ability and heading, Lot rewards and slot labels or captions. Learning copy retains its size. Use landscape US Letter at actual size. The ruler measures two inches. The 750 × 1050 trims measure 2½ by 3½ inches at 300 ppi.

## Evidence

The inventory binds 120 original faces and both backs, their print exports, 281 shared inputs, card recipes and the 270 selected facts. Forecasts in source01/source-spacing.csv belong to a previous study. The two lots folders contain 180 renders per build for all 30 Lots. Each words folder contains 12 renders across two Words. Every version has a native image, print trim and placement record. PENTATEUCH in these folders is a later iteration of that pilot.

* REMEMBER and NAKED fit by moving headings beside the second lines of the quotations. The first quotation moves down 30 native rows. The second retains its ink. Scripts and three facts are unchanged. On NAKED the p and th of the joined component come from intact examples in the same ability. The record gives the original locations and overlap. REMEMBER still has little space at the old bottom rule. Include it in the reading test.
* The 170 slots have 139 visible joins in the source. CHORUS repeats the first plus from the card after slot four. Each set has 140 joins. CREATION moves the last two blank slots and brace together. The smallest measured gap between print rectangles is one pixel at a base and brace. Include those fine gold marks on the paper checklist. Ability leading has a separate four-native-pixel minimum.
* CREATION's fifth base is already light in the original. Crown, base and brace windows retain at least 80% of their original coverage below red 160. Each sign must span at least six pixels on both axes below red 145. Rigid parts match their source pixels before print conversion. See lot_batch.py for plate limits.
* Both builds matched. verification.json records 32 embedded RGB images and eight rulers. regression.py checks all 192 alternatives on disk, the two delivered files and 21 intentional errors. checks/regression.json lists them. All tests use deterministic image and record comparisons. No card lettering uses a substitute font. Guide fonts label the sheet outside the cards.
* This comparison addresses REQ-PPAUG-046, 052 and 053. Across this build and box-02, 35 distinct faces have D/E/F studies. The other 85 Words, a complete matching proof edition with backs and the two-sheet illustrated guide under 048 and 049 remain open. Private-hand reading, one uncoached Chapter and loaded box closure with both folded sheets still need physical observations.

## Reproduce

Use Python 3, Pillow, ReportLab and Poppler in deck-03 with the pinned sibling folders. Use fresh names to make another copy. These commands leave the original pairs intact.

    python3 -B inputs.py source03
    diff -qr source01 source03
    python3 -B lot_batch.py lots03
    python3 -B difficult.py words03
    python3 -B sheets.py 03 pages03
    diff -qr lots01 lots03
    diff -qr words01 words03
    diff -qr pages01 pages03
    python3 -B papercheck.py
    python3 -B regression.py
    python3 -B seal.py --check

make_proof.py assembled sheets.py and papercheck.py from box-02 and checks_header.py. papercheck.py checks the supplied pairs. seal.py covers both fixed builds, evidence and receipts. Keep future builds separate.
