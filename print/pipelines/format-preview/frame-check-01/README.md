# Hypertext print scale

[Open the one-page proof](proof/Hypertext-Print-Scale.pdf) on landscape US Letter at Actual size. The ruler should measure two inches. If it measures less, the print dialog has reduced the entire sheet. Each cut card is 2½ × 3½ inches. The paper surrounding each set of marks lies outside the card.

## What changed

The first comparison isolates the border. The original September file put the 650 × 975 pixel illustration and its own frame inside a second margin. The September 14 correction fits the same source at 689 × 1034 pixels inside the same 750 × 1050 cut. The remaining space around the source is 31 and 30 pixels at the sides and 8 at each end. The source has its own decorative frame. The 825 × 1125 upload file includes bleed outside the cut. Using that entire file as a home-print card would shrink it again.

The final comparison keeps this correction. The right-hand version uses the paired language study, with 1.2 times the corrected ability lettering and unchanged learning letter dimensions. This puts the ability at about 1.27 times the September scale and the learning text at about 1.06 times. Actual ink heights round to pixels. Recovering that space does not guarantee a reader can read the small print.

## Evidence

The [original playtest index](../../christmas-2026/checks/playtest-review/coverage/Hypertext-Playtest-Index.html) records the double frame as F02. The additional [chat observation](observations.csv) applies to the earlier physical copy. Its exact file and printer settings are unknown. The proof uses archived September files for comparison. There is no physical result for this sheet.

The proof supports REQ-PPAUG-046, 047 and 053. It uses the studies for 054 and 055. The first two columns use the saved masters from 66980122 and the Christmas print inventory. The last column reproduces the MIGHTY and SCATTER files without resampling. The check covers the matching frame and type scale on PELEG and SPEAK as well. Only MIGHTY and SCATTER appear on paper.

Run from this directory with Python, Pillow, ReportLab, Git and Poppler. The build reads the original worktree and local media. Each output directory must be new. The retained results are in proof and repeat. To check them, run `python3 -B verify.py`. For a fresh pair in a clean copy, run `python3 -B proof.py proof` and `python3 -B proof.py repeat` before verification. The [geometry record](proof/geometry.json) stores source and print digests for each comparison, the current print inventory, placement coordinates and the output digest. The check extracts the six images, compares their pixels, measures the cut marks and ruler in the PDF and checks a 300 dpi raster. The sheet requests no viewer scaling. A print dialog can override that preference.
