# Hypertext · the first four full panels

Use paper01/Hypertext-Panels-15.pdf and paper01/Hypertext-Panels-20.pdf for the actual-size comparisons. Each sheet places the Christmas print beside A Classic, B Reading and C Inline. US Letter, landscape, 100% scale. The distance between the outer ticks is 2 inches or 50.8 mm. Screens, enlargements and detail views do not establish reading performance in hand.

The four examples are PENTATEUCH, STONE, SCATTER and MIGHTY. These are comparison proofs for REQ-PPAUG-046, 051 and 052. No layout or edition is approved. Delivery receipts are in receipt.json. Earlier two-card panels are superseded. The old substitute-type proof is invalid for judging fit.

## How to reproduce the files

Use this directory and the pinned Python, Pillow, ReportLab and Poppler versions in manifest.json. Keep the sibling input folders in place. Use output directory names that do not exist.

    python3 -B export.py attempt1
    python3 -B export.py attempt2
    python3 -B proof.py attempt1 sheets1
    python3 -B proof.py attempt2 sheets2
    diff -qr draft01 attempt1
    diff -qr attempt1 attempt2
    diff -qr paper01 sheets1
    diff -qr sheets1 sheets2
    python3 -B verify.py
    python3 -B manifest.py --check

verify.py checks the saved builds draft01 and draft02 and both paper folders. Each index names the expected card at each position. The checker compares RGB samples from every PDF image with the saved trim, checks all captions and margins, and renders every page at 300 dpi to measure the ruler. See verification.json and inspect/pages.jpg. The original page images remain inside the PDFs. The JPEG overview is for navigation only.

## What changes

* The template uses existing raster art and lettering. No new card fonts, generated imagery, model calls, OCR, or external services enter the layout. The four guide fonts in proof.py are confined to the page outside the cards. The frame uses the September processor. Its output must equal the recorded Christmas original before a variant can be built. The trim is 750 by 1050 pixels from the 825 by 1125 print image.
* On Words, the factor applies to the ability heading and play text. Connected marks remain whole. For three joins on MIGHTY and one on SCATTER, recipes.py names intact occurrences from the same ability. Each JSON record gives their positions and overlap measurements. STONE keeps its own sans lettering. Only the repeated “they” at the Genesis 11:3 line break is omitted to match the recipe.
* The verse headings, verse text, scripts, transliterations, reference lines and trivia retain their original scale. Some unprinted space between fields is redistributed. The two lower rules on SCATTER and STONE move seven source rows to clear the descenders. The measured last gaps in source pixels are 7 for MIGHTY, 5 for SCATTER and 6 for STONE. Each sample Word uses the three ordered facts from trivia-01. Checks cover the actual masks, three bullet marks and six occupied lines. STONE has 454 characters across three facts. These checks establish ink retention and geometry. Whether the new spacing supports reading still needs testing.
* On PENTATEUCH, the factor applies to the two reward lines and five slot names. The five icons and four plus signs stay at their original scale. The folds at the ends of the ribbon narrow. The verse and five context lines keep their original lettering. Lots have no trivia.
* The variant records contain the complete native and print image fingerprints, changed bounds, scale, ordering and source references. The source and metadata remain separate. New builds never write to either source checkout.

## Limits

These four samples cover 24 layouts. The other 116 faces need finished renders, including a resolution for the missing sign in CHORUS. Prior measurements alone cannot certify the rest. The bolder alternatives must give the ability more room while protecting the learning sections. The matching illustrated two-sheet guide, private-hand reading, one uncoached Chapter and loaded box closure with the intended stock remain open. The two backs and the existing holiday edition remain unchanged.
