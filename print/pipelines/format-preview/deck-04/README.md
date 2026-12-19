# Hypertext · Reading flow

Open **pages01/Hypertext-Flow-15.pdf** and **pages01/Hypertext-Flow-20.pdf**. Use US Letter landscape at actual size. One printed card should measure 2½ by 3½ inches and the ruler should measure two inches. Each sheet compares the Christmas print with D, E and F at identical trim. D gives the title a band, E separates the instruction into two steps and F reads down the left column first.

* GRACE separates what everyone draws from what the active player receives. Check the end of the longer second quotation.
* MULTIPLY keeps “CONTEXT four or more” together. Two lines of Hebrews 6:14 touch in the original. Both verses move as intact blocks beside small headings.
* DISCORD keeps the first passage intact. Its two lines touch in the source. The heading sits above and the second passage sits beside its own heading. The right column of ability F begins with the condition.
* FLOOD carries the closing marks of Matthew 24:39 in from the original border. A fixed cutoff at x = 964 would have missed ink reaching x = 976 on the 1024-wide source.

## What the evidence covers

The files in cards01 and cards02 hold 72 Words in three layouts at both gains. They match across 1,369 files per build. Each version includes a full native image, the frame-fitted trim at 750 × 1050 and a record of source windows, placements and checks. Only the ability lettering and heading grow. The two language areas, reference lists, original scripts, three ordered facts, art, numbers, icons and ornaments outside the allowed text window stay in place. Both original backs are pinned with the earlier inventory. No variant has been chosen.

The intact source order and component masks govern the layout. Every proposed ability break must agree with the word count, full blank columns and the opening across the middle of the line. Three-column spaces stay inside an intact group. Narrow openings inside Draw and NOUN stay closed. The verses use a separate register for the citation and the em dash. The script preserves source order across whole groups, moves the existing lettering at its original scale and checks each dark core. The two touching quotations above have separate rules. The source images provide the lettering. No recognition model, generated letter, replacement type or automatic visual verdict enters the process.

The tests compare placement, margins, printed strokes, spacing and contrast against the original. Seven print pixels on DISCORD fall into overlapping source rectangles on adjacent lines. They have to pass a second check against the specific neighboring stroke and its printed destination. All seven are recorded in each of the six versions. This accounts for the 42 shared samples in the regression. An unmatched stroke blocks export. The minimum measured ability line clearance is four native pixels over the four-pixel horizontal neighborhood.

The proof check compares 32 extracted images at 300 ppi, page geometry, captions, trim and eight 600-pixel rulers. The batch check reopens 432 outputs, replays their records and rejects 28 intentional changes. The stored receipts match both attachment hashes. These are geometry and pixel tests. Human confirmation of the text on stock, hand reading, the uncoached Chapter and loaded box fit remain open.

## Scope and use

Together with box-02 and deck-03, 107 distinct faces have complete D/E/F studies. Thirteen Words in remaining.json still have an open contact or edge check. fragments.py, hover.py and plates150.py are experimental evidence only. The first test directories pilot01, probe01, proof01 and study01 predate the final line-break guards. Use only cards01 and cards02. The earlier rulebook and the Shore studies retain their original edition boundaries.

This comparison supports REQ-PPAUG-046, 052 and 053. The finished cards and matching two-sheet guide under 048 and 049 remain open. Production masters are unchanged.

Use Python 3 with bytecode disabled and the pinned siblings. For a fresh run choose new names, e.g. cards03 and pages03. The verification programs default to the two supplied builds.

    python3 -B seal4.py --check
    python3 -B batch4.py cards03 "$(python3 -B -c "from units import *;print(','.join(sorted(simple+more)))")"
    diff -qr cards01 cards03
    python3 -B flowpages.py 03 pages03
    diff -qr pages01 pages03
    python3 -B verifyflow.py
    python3 -B verify_batch.py
