# Rejected on 12 December 2026

**Withdrawn.** Both PDFs and the screenshot used substitute lettering. The fit counts and +20% recommendation below are invalid. The operator requires visual consistency. Use the [restored comparison](http://127.0.0.1:7778/hypertext/#w003) and the [original lettering study](../original-type/) for REQ-PPAUG-046. Do not publish this archive.

# Hypertext type study

[Start with Mighty’s play text](http://127.0.0.1:7778/hypertext/#type-w003-play) or [see all three illustrated cards](http://127.0.0.1:7778/hypertext/). The picker covers 90 Words and 30 Lots. [Print history](http://127.0.0.1:7778/hypertext/prints.html#w003) still compares the September and Christmas prints, including both backs.

**Try +20% first.** Mighty’s second action starts on a fresh line. At +15% it starts in the middle of a line. Scatter, the longest ability at 221 characters, fits on four lines in both studies. The main differences are the line breaks, alignment, contrast and space between lines. The five percentage points between the alternatives give Mighty only about 0.04 mm more lowercase height.

## Paper test

Open [the full four-page PDF](Hypertext-Type-Proof.pdf). Page one pairs Mighty with Scatter. The other pages test Peleg and Confuse, Pentateuch and Creation, then Sodom and Assembly. Shore offers [the shorter first sheet](checks/Mighty-Scatter.pdf). The full PDF uses the original lossless card crops. The smaller sheet uses JPEG for the artwork. Both use vector outlines for the new type.

Print on US Letter at **Actual size** or **100%** with scaling turned off. The line should measure 2 inches or 50.8 mm. Each illustration measures 2½ by 3½ inches. Try the cards from your usual seat under ordinary room light. Check whether a reader can follow both halves of Mighty, find Scatter’s threshold and distinguish the two Letter values on Creation without leaning in. An easy screen comparison cannot tell us whether that will be comfortable on paper.

## What fits

| Measure | Christmas | +15% | +20% |
| --- | ---: | ---: | ---: |
| Mighty lowercase height, estimated | 0.85 mm | 0.97 mm | 1.02 mm |
| Lines on Mighty | 3 | 3 | 4 |
| Words that need four lines in the study | — | 9 | 11 |
| Words that need space beyond the new standard panel | — | 20 | 50 |
| Layouts passing the fit checks | — | 120 | 120 |

The trials use Noto Sans Condensed Medium, a flat light background, a short inline heading and left-aligned Word text. The first trial with a wider face ran out of room on 18 Words at +15% and 31 at +20%. The current trials keep each target height. The largest extension needs 24 rows at 300 dpi, about 2 mm. The study uses clear space and thinner decorative separators below the ability. Those panels move at their original scale. It leaves the illustration, cost and stat pips in place. The 25 illustrated Lot diagrams use two rows and retain the original symbol shapes. The five grouped diagrams keep their empty slots and braces. All 170 slots and the printed point and Letter values are accounted for.

The baseline is the Christmas print at its finished trim, using the 750 × 1050 crop at (37, 37) in each verified 825 × 1125 master. For each Word, the median of the main lowercase cluster in the printed ability estimates x-height. For Lots, the study measures capitals separately for each caption and reward line. The new outlines set the height of “x” or “H” to 1.15 or 1.20 times the estimate. These are geometric targets. The source is a raster, letter shapes vary, and rounding to whole 300 dpi pixels sometimes maps both trials to the same pixel height. The extra precision in the display helps compare the targets. It does not imply that a paper measurement is accurate to a hundredth of a millimetre.

The close-up uses a common width and preserves scale. The site uses compressed screen assets. The trials illustrate how type could fit and do not change the Christmas deck or authorize production. A production change still needs the full-card generation and review process under the project print skill. Keep the complete ability wording, icons, costs, pips, artwork, verses, language notes, trivia and footer in that review. Physical readability is open.

## Evidence and reproduction

The request is REQ-PPAUG-045, project 851b5281b2414382, from the December 12 feedback in turns 5915b123fef91437 and 6c2a5827e9e8ecd8. This is the illustrated study. The earlier reading aid remains a separate draft. The prior 251-file Shore version is preserved under the format preview’s before-reading folder. The study was published as the owned static app hypertext at revision 5c32d8a04e1bfd481ed9ed362a94529d.

- [Fit by card and size](checks/fit.csv) records the measured baseline, targets, line pitch, clearance and space used. The [source measurements](checks/measure.json) and [layout plan](checks/plan.json) give the input samples and complete draw instructions.
- [Validation](checks/validation.json) covers wording, values, geometry and rasterized proofs. All 30 card rectangles and all five ruler lines passed at 300 dpi. [High-resolution crops](checks/at-1200dpi.json) check individual Word trials at 1200 dpi.
- The [staged](checks/staged.sha256) and [served](checks/live.sha256) file lists match across all 257 files. [Browser checks](checks/public-comparison.json) cover the 120 cards, both trials, the PDF download, links, filters and 12 viewport sizes. [Print history checks](checks/served.json) cover 244 image decodes, both views and 11 viewport sizes.

Run the following from this directory with the original Christmas worktree, the saved pre-study assets and the local Playwright runtime. The site’s study.js, study.css and index.html are maintained directly. Only the site directory is published. The build uses no generation service.

```sh
export PLAYWRIGHT_BROWSERS_PATH=/home/cap/.hermit/primes/.workspaces/cap/beltbattles-artcat/ms-playwright
python3 assets.py
python3 gauge.py
python3 draw.py
python3 proof.py
python3 quick.py
python3 stage.py
python3 validate.py
python3 raster.py
python3 verify_site.py local
node study-test.mjs
node verify.mjs
```
