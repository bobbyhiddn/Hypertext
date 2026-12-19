# Hypertext · Original lettering at print size

[Open Mighty](http://127.0.0.1:7778/hypertext/lettering.html#w003) · [Try Build](http://127.0.0.1:7778/hypertext/lettering.html#w002) · [Try Pentateuch](http://127.0.0.1:7778/hypertext/lettering.html#l002) · [Compare September and Christmas](http://127.0.0.1:7778/hypertext/prints.html#w003)

**Start with +15% as a layout target.** It cleared five more cards than +20% did. Neither size clears the full deck. Mighty and Scatter show exactly why. Some of their strokes touch the line below. Scaling up the same three lines carries the problem forward and runs past the inner frame. The horizontal strip shows how far the text extends. It is a failed placement.

[Open the four-page print comparison](Hypertext-Original-Lettering.pdf) on US Letter at Actual size. The line measures 2 inches or 50.8 mm from tick to tick. Each full card measures 2½ × 3½ inches. The screen comparison uses compressed images. Use paper to judge the size of the lettering.

| Sheet | What to look for |
| --- | --- |
| 1 · Mighty and Scatter | Can you tell who discards and whose Page supplies the CONTEXT threshold? Check the touching lines. |
| 2 · Pentateuch and Creation | Check the centered reward lines, both values, the five type slots and the pair. Creation still crosses the frame. |
| 3 · Build and Sodom | Build clears +15%. At +20% its reflow needs 36 rows where 35 are available. Both Sodom layouts clear the test. Check the upper right and the bottom row too. |
| 4 · Assembly and Chorus | Keep the braces together. Inspect the separator between the adjacent ADJECTIVE slots on Chorus against the Christmas print. |

## Results at unchanged trim

| First pass | +15% | +20% |
| --- | ---: | ---: |
| Word layouts within the measured space | 41 | 36 |
| Lot layouts within the measured space | 27 | 27 |
| Total within the measured space | 68 | 63 |
| Touching strokes across lines | 14 | 14 |
| No confirmed clean break | 29 | 29 |
| Reflow needs more height | 6 | 11 |
| Diagram too wide | 2 | 2 |
| Check an original separator | 1 | 1 |
| Total requiring more work | 52 | 57 |

Grace, Build, Noah, Terah and Mother clear only the smaller change. Creation and Exodus need diagram work. Chorus needs a visual source check. The 29 uncertain breaks are a limit of this conservative test. They may have other valid layouts. See [measurements by card and role](checks/fit.csv), [exceptions by card](checks/exceptions.csv) and [all placements](checks/plan.json).

The Christmas lowercase height on Mighty and Scatter is about 0.85 mm. The two targets are about 0.97 mm and 1.02 mm. The difference between the two enlarged samples is only about 0.04 mm before rounding. The approximate baseline comes from the most common cluster of lowercase component heights. For Lots the sample measures capitals by reward and caption. All targets scale the corresponding print fragment by exactly 1.15 or 1.20 along both axes. Subpixel estimates do not predict comfort.

## How the geometry was checked

The 750 × 1050 crop starts at (37, 37) in the 825 × 1125 Christmas print master. The September 14 revision 49bdd0e0 changed the whole face from 650 × 975 to 689 × 1034. The same trim now holds about 6% more scale in each direction. All 122 Christmas print hashes match those LFS pointers, including the two backs. No source image change was found from 66980122 to this Christmas checkout. This establishes continuity for the recorded print set. It cannot establish what other physical proofs may have been tested.

The ability, its heading, values and diagrams come from the actual pixels of each print. Letter weight, color, capitalization, emphasis and aspect follow the source. The study reuses original parchment and ribbon textures and moves intact panels through blank spacing. Wrapped Words require a clear horizontal gap and at least four clear columns for a new break. The reading order stays fixed. Connected text stays intact. The Lots keep their original caption, symbol, plus sign, brace and slot pixels. A separate line gives the points room. The diagram can move to two rows at an empty gap. These are measurement drawings only. They cannot be used as production input.

The source checks cover every dark or light stroke at the defined thresholds in the play regions. They cannot prove the semantic fidelity of the preexisting lettering or clear every ambiguous mark. Layout acceptance is provisional. A production change must follow the Hypertext complete-card pipeline, retain the September fit and pass the independent content, style, print and human reviews. Keep the current Christmas deck for play until a replacement passes.

## Evidence and reruns

REQ-PPAUG-046 supersedes the **rejected** condensed-type experiment under 045. Both former PDFs and the screenshot are marked rejected. The historical model link remains. Revision 17 added 046 to evaluation and family play. At revision 20 both links and their constraints remained present. All 50 declarations reconciled with no missing requirements or nodes. Physical confirmation remains open under 046, 048 and 049.

The local Shore app is hypertext at revision fd44870a6edec333e3d54be78bbaa117. All 258 files matched, including all 244 restored images. The comparison offers linked history, all 120 illustrated faces and two sizes on phones and desktops. The earlier links still open the matching print. The former proof URL and rejected study assets returned 404.

Reproduce inside this directory with the Christmas worktree, LFS data and the existing local Python and Playwright runtimes. Changes to an input require fresh review before use. Run these commands in order.

```sh
python3 verify_master.py
nice -n 19 python3 census.py
nice -n 19 python3 measure.py
nice -n 19 python3 paper.py
nice -n 19 python3 verifyprint.py
nice -n 19 python3 stage.py
bash test.sh local
bash test.sh served
```

Use the last command only when the current local candidate is the revision being served. Only site/ is a web artifact. The intermediate restored comparison and hashes are in restored/. The PDF and evidence stay outside the site. See [print checks](checks/paper.json), [contact sheet](checks/paper.jpg), [browser checks](checks/study-served.json), [history checks](checks/served.json) and [served hashes](checks/published.sha256). Run verifyprint.py for the 24 card rectangles, four rulers and sixteen sample comparisons rendered at 1200 dpi.

For a physical check, record the printer setting, measured line, normal viewing distance and light. Let each player read a private hand independently. Record any missed word, value or symbol and whether the player had to lean in or ask for help. Then test one Chapter without coaching. Check box closure separately with both folded sheets and the full game on the intended stock.
