# Hypertext · Regrouped text boxes

Open **print03/Hypertext-Boxes-15.pdf** or **print03/Hypertext-Boxes-20.pdf**. The four pages cover SCATTER, MIGHTY, STONE and PENTATEUCH. Each page compares the original with three structural options at the same trim. Use landscape US Letter and actual size. The outer ticks span two inches. On paper the cards should measure 2½ by 3½ inches.

D gives the whole ability a single title band. E places the first action above its next step or condition. F starts in the left column and continues in the right. For a useful first comparison, look for the condition in E on SCATTER. All three pair each verse with its reference and keep the two language panels in their original positions. On the Lot, compare the single ribbon, the stacked rows with aligned values and a separate column for each reward.

The percentages apply to the Word ability and heading, or the Lot rewards and five slot labels. The learning type keeps its original size. Every Word uses three ordered facts, including the 454 characters on STONE. A fact that wraps still counts once. PENTATEUCH carries no trivia.

## Scope

This is a print comparison under REQ-PPAUG-046, 052 and 053. The older A, B and C comparisons in template-02 illustrate the first experiments. Some of their reference gaps tightened. They do not meet the newer learning requirement. Use D, E and F for the current comparison. No design has been selected for the deck. The proof in box-studies-01 is an intermediate experiment and uses the earlier spacing. The two print01 and print02 builds here have an obsolete page caption. Only print03 and print04 include the corrected wording.

These are four samples. The other 116 faces, full edition checks including both backs, a matching illustrated two-sheet guide, private-hand reading on stock, one uncoached Chapter and closure of a fully loaded box remain open. The guide in fold-02 matches the Christmas originals. No sample carries an approval, signature or order.

## Method

Each build takes the original RGB raster and canonical copy. It uses local, deterministic geometry and intact masks from the existing artwork. On MIGHTY and SCATTER the recorded same-card donor letters handle three contacts and one contact respectively. STONE omits the extra “they” in the original Genesis line break. The source copies remain intact. No card text uses replacement fonts. The guide fonts in pages.py label the sheets outside the cards.

* On Words, the play box ends above the paired references. The area from native row 1028 through 1428 is unchanged, including script marks and the references. The lower divider moves seven rows on SCATTER and STONE. At print resolution the full width from row 704 through 963 matches the Christmas original exactly. Each retained verse fragment is translated without resizing. The space between the testaments is measured across the columns. Within each column the heading, reference and quotation keep at least the specified original gaps. A new break on the one-line New Testament quotation uses a four-source-pixel minimum.
* PENTATEUCH keeps the original sequence, corners of the diagram, five icons, four plus signs, verse and full context. The folds of the existing ribbon narrow for the larger lettering. The separators inside the new reward boxes carry no new game symbols.
* The central checks compare every placement with the recorded source masks, check the original print processor against the original trim, then compare the finished native and print versions. Contrast is a raster measurement of the span from the fifth to the ninetieth percentile of luminance in each matched learning region. It cannot certify how a printed card reads. The print check also looks for dark neighbors around the original strokes after resampling. No model evaluates or repairs a card.
* All 24 layouts matched between two independent runs. The proof checks compared 32 embedded RGB images with the expected exports and measured eight 600-pixel rulers at 300 dpi. See verification.json for the measured spacing, contrast and dimensions. The negative tests in regression.py intentionally lose a reference, script, verse, or trivia item and require rejection. Results are in checks/regression.json. The contact sheets are navigation aids only.

## Reproduction

Run inside this folder with Python 3, Pillow, ReportLab and Poppler. The source folders and versions are pinned via the template-02 manifest. Use fresh output names. The supplied verify.py checks trial01, trial02, print03 and print04. make_tests.py assembles it from compare.py and the frozen PDF checks in template-02.

    python3 -B ../template-02/manifest.py --check
    python3 -B deck.py cards-a
    python3 -B deck.py cards-b
    diff -qr cards-a cards-b
    diff -qr trial01 cards-a
    python3 -B pages.py cards-a sheets-a
    python3 -B pages.py cards-b sheets-b
    diff -qr sheets-a sheets-b
    diff -qr print03 sheets-a
    python3 -B verify.py
    python3 -B regression.py
    python3 -B seal.py --check

receipt.json binds the two sent files to their delivery records. The saved source data and production branch were left unchanged.
