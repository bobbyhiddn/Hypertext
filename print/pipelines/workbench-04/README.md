# Hypertext Christmas layout workbench

[Open the workbench on local Shore](http://127.0.0.1:7778/hypertext/workbench.html#01-w003)

This study leaves the choice of layout to the operator. The stepped divider in proof 03 was rejected. The four difficult Words are MIGHTY, SCATTER, ARK and NAKED. Each of the ten tabs uses one fixed set of straight boundaries for all four Words. The remaining deck, paper readability, print approval and ordering are outside this comparison.

## Compare at card size

Place a ruler across the line. Adjust **Screen scale** until the end marks are 2 inches (50.8 mm) apart. At that setting the cut card represents 2½ × 3½ inches. Reset restores 96 CSS pixels per inch. Recheck after zooming, moving to another screen or reloading the page. The enlargement is for checking details. The browser’s print view uses physical inches independently of screen scale. Select 100% and disable page fitting, then measure the printed line.

Use the four Word buttons. Select a numbered tab with touch, mouse or the arrow keys. To alternate between candidates, pin one, open another, then use **Go to** and **Back to**. The link in the address bar carries the tab and Word. Scale and pin are local to the open page. The first tab is the starting view. No layout has been chosen.

| Tab | Reading order |
| --- | --- |
| 01 Parallel | Wide ability, parallel verses, paired language notes |
| 02 Ledger | Headed ability at left, two verses at right, languages below |
| 03 Center | Verse pair, headed ability, languages |
| 04 Lexicon | Wide ability, languages, citation-led verses |
| 05 Lines | Languages, wide ability, two full-width verses |
| 06 Columns | Citation-led verses, ability down the left then the right, languages |
| 07 Chronicle | Two full-width verses, ability, languages |
| 08 Foot | Languages, verse pair, wide ability above the facts |
| 09 Margin | Languages, then ability beside two citation-led verses |
| 10 Bookends | OT verse, languages, ability, NT verse |

## Evidence

The source is the verified registration from print-prep-03/run01 and the original masked lettering used there. The renderer reuses the ink with the ability at +20% and learning text at original size. It retains the September 14 fit in the 750 × 1050 cut, the image, stats, three facts and footer. The shapes are fixed in plans.py. lines.py and place04.py use integer measurements, source baselines, protected phrases and gap constraints. The checks compare the registered foreground and trim to the original, including accents and previously separated contacts. Nothing in this build calls a generative service.

The screen files use high-quality compressed images. The local lossless records in build01/registration include a native PNG, a trim PNG and a JSON measurement record per view. build02 is an independent repeat. The earlier 12 featured preview images converted to AVIF retain their dimensions. Their originals and hashes are recorded in build01/archive.json. All historical pages remain accessible from Earlier studies. The previous complete site stays in format-preview/panels-web-02/site.

The verified publication is the owned static hypertext app, revision d3840fc83b9b22d097b4c5ebb49c64b5. Only site/ was published. checks/before.sha256 covers the previous 261 files. checks/local.sha256 and checks/served.sha256 match for the 273 current files. checks/local and checks/served include all 40 screen captures at both reference sizes, the pixel comparisons, 120 browser visits at three widths, 18 route checks, image dimensions and a one-page print sample. Browser checks cover a fresh load, keyboard and touch, scale, screen reset, print size, pinning and fixed card position. These are digital checks.

## Reproduce locally

Run in this folder on the same workstation with the original checkout, LFS objects and proof inputs available. Keep the recorded builds. Supply two fresh directory names to verify04.py. The assembly script uses build01 and build02. For a new edition set its two build references in publish.py to the matching fresh pair. Browser checks use a loopback server only for the duration of each local run.

```sh
python3 -B verify04.py repeat01 repeat02
cmp build01/manifest.json repeat01/manifest.json
python3 -B publish.py assemble
bash browser-check.sh local
python3 -B publish.py served
bash browser-check.sh served
```

The last two commands are read-only checks against the current Shore publication. The three earlier studies are [prints](http://127.0.0.1:7778/hypertext/prints.html#w003), [lettering](http://127.0.0.1:7778/hypertext/lettering.html#w003) and [boxes](http://127.0.0.1:7778/hypertext/panels.html#w003-15).
