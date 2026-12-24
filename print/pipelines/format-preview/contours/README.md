# Hypertext · Study 03 · Room between the lines

**Use the four-page Hypertext-Spacing-Study.pdf at 100% on US Letter.** Each page includes a two-inch bar. Compare the color and proportion of the original lettering first. The strips isolate spacing at the target size. A reader still needs to handle the printed cards.

1. REMEMBER, ASCEND and STRANGER show the difference between increasing the type and adding a line. +15% preserves shorter blocks on two of these three. REMEMBER spends all measured space at either size.
2. The two-line Lot reward needs a wider writing area. CHORUS and JUBILEE show the difference a single plus sign makes.
3. MIGHTY, SCATTER and HOVER show why some lines must remain intact. The page lists all 17 holds.
4. Original faces and backs flank the illustrated covers of the two folding guides. The 16 layers exclude extra thickness at the folds.

## What was measured

At both +15% and +20%, **74 Word layouts** have room in the spacing model. **29 Lot layouts** depend on new ribbon geometry. **16 Words and one Lot** remain unresolved. These are placement studies, with no finished enlarged faces. The Word and Lot examples measure the information needed during play. They do not certify a change to every block of small print. The PDF uses the guide family's fonts only for commentary. All card lettering shown comes from the deck itself. The rejected substitute-type study has no role in the measurements.

* The reference is the Christmas 750 × 1050 trim at 300 pixels per inch. The 1024 × 1536 artwork occupies 689 × 1034 pixels. Use the mean of the two scale factors for intact native lettering so width and height scale equally. For Lot rewards use the 300 ppi print pixels directly.
* In ledger.csv each card has one row per increase with source and print digests and selected ink heights in mm. This supersedes the geometric counts in native-fit/results.csv only. Original kit, guide, comparisons and previous studies stay separate.
* The 13 rows in new.json include both sizes of SPEAK as a control. For these rows fit3.py looks for interword cuts in at least six clear source columns. It moves complete runs, measures opposing contours including neighboring columns and centers each new line. Any space reclaimed elsewhere must clear ink and leave the same total change in the two language columns. verify3.py audits the source pixels and margins. clears.json records actual ink gaps. Smallest modeled separation on REMEMBER is 4 native pixels at +15% and 3.5 at +20%. The last fraction of a pixel needs particular scrutiny after rasterization.
* contacts.py preserves the source colors. Its diagnostic alpha mask at the lower gold rule on ASCEND and BROTHER excludes gold outside the strokes. Measurements conservatively include the uncertain fringe. Recheck these two, NATION and HAGAR against the lower rule on an actual complete card. No strip is a production element.
* A two-line Lot reward must keep Chapter points above the Portion values. ribbon_check.py uses eight print pixels between the four pieces of the first line and keeps the second line intact. Center widths 552 and 576 pixels replace the current 507 in the model. The full 624-pixel ribbon then leaves 36 or 24 pixels per end. Inspect the folds and ornament after full-card rendering. The finished diagram including the PAIR brace still needs independent review.
* The comparison of 30 recipes and the actual diagrams in lot-audit.csv records 170 slots and 139 of 140 expected separators. CHORUS is missing the sign between positions four and five, even though its older gate reported five signs. The 30 coarse fill checks and 1,350 Word pip positions passed offline on these originals. Those checks cannot determine whether a person reads a diagram correctly. CREATION and the following Lot have outdated manifest digests. The replacement source objects are identified in the last column and match the September 14 pointers and Christmas evidence.
* history.csv checks earlier local rasters. Identical bands still carry the junctions. A different band cannot automatically supply replacement lettering. bands.png, joints.png, dots.png, lots0.png through lots2.png and new-lines.png are inspection views at arbitrary magnification.

## Recheck

Run `bash check.sh` here. It rebuilds the placement model and ledger, runs negative controls, rebuilds all pages, tests sizes and extracted labels, renders and checks all four rulers, and verifies recorded digests. Print scale still depends on the output device. To repeat the independent offline gate, use the Hypertext virtual environment with the Christmas checkout as working directory and run this directory's offline.py with Python -B. Use originals.py and scan_lots.py to recreate the inspection views. lineage.py reads local Git history and is independent of the quick rebuild.

## Release boundary

Only complete card creation through the supported workflow can produce revised masters. Preserve the precise type, text, emphasis, colors, ornaments, icons and back pairings. Check every finished face and both backs against the approved sources at real size and against the two guides. A physical test needs private-hand reading, one uncoached Chapter and closure of the loaded box with both folded sheets, all cards and normal contents on intended stock. Keep those observations separate from these measurements.
