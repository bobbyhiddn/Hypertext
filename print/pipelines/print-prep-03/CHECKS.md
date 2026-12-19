# Proof 03 verification

[Review index](Open.html) · [Deck](press01/Hypertext-Christmas-Proof-03.pdf) · [Comparison](Hypertext-03-Comparison.png)

Two clean builds of the same design match across 487 files apiece. Both imposed PDFs match. All sources were compared to the earlier 122-entry [inventory](../print-prep-01/source-check.csv). Its count of 86 missing layouts is historical. This edition rebuilds all 90 Words. The 30 Lot trims and both backs are unchanged, including the original 848 × 1264 back masters. The archived proof 02 integrity check passed.

## Recorded checks

* [Geometry](plate-checks.json) and [card by card results](divider-review.csv) cover all 90 Word trims. The central line is at x 312, steps to x 381 at y 620 and returns near y 701. The verse rule is at y 670. Seven protected strips per card were compared with the blank plate and with each other at native and cut resolution. Every check uses the actual decoded pixels. The two builds also match outside the shared strips.
* [Spacing](spacing.csv) records 2,806 native and cut measurements. [The study checks](run01-measures.csv) also compare the dark ink profiles on MIGHTY, SCATTER, SPEAK and PELEG to both original registrations. All 80 extra comparisons passed.
* [Content](contents.json) covers 270 selected facts, 1,350 pips, 273 Old Testament list entries, 248 New Testament entries, 170 Lot slots and 140 joins. The 3,883 checks on Word lettering include contrast and stroke presence. The comparison uses the exact six trims, with their [locations and hashes](comparison.json).
* [PDF and guide](verified01.json) cover the embedded RGB data of 240 placed images, identical cut size, 30 scale rulers, ticks, page order and the change of backs on sheet 12. The 19 abilities, 11 printed windows and 29 playtest entries still agree with guide 03. The [negative controls](negative-checks.json) reject 26 deliberately broken cases.
* The renderer checks exact registered mask coordinates, shapes, case, order, dimensions, margins and source pixels. The correspondence between the original lettering and card records relies on the existing registers. Some verse fragments carry the text of the entire passage as their label. The saved component IDs identify the actual ink. This is not a fresh transcription or a physical reading.

## How to verify

Use this directory on the original workstation. Keep the earlier assets and pinned source copies in place. These commands read the saved files.

    sha256sum --quiet -c SHA256SUMS
    diff -qr run01 run02
    diff -qr press01 press02
    python3 -B release_check.py

To produce a fresh pair, use two unused numbers. The PDF step uses ReportLab and the independent checks use Poppler. The front layout uses only local raster data and deterministic Python and Pillow code.

    python3 -B edition.py run03
    python3 -B edition.py run04
    python3 -B press.py 03 04
    python3 -B verify_print.py 03 04
    diff -qr run01 run03
    diff -qr press01 press03

These scripts regenerate the edition reports in place. Verify the saved files again afterward.

    python3 -B inspect_set.py run01
    python3 -B measures03.py run01
    python3 -B ledger03.py
    python3 -B regress.py
    python3 -B compare03.py
    python3 -B review03.py
    python3 -B release_check.py
    sha256sum --quiet -c SHA256SUMS

The renderer starts in edition.py. The files contacts03.py and measure03.py split the three cross-line verse joins and STONE’s registered play runs. The contact partition retains 541 source samples on NAKED, 379 on MULTIPLY and 422 on DISCORD. STONE excludes only the previously documented duplicate of 542 samples. The shared frame is in frame03.py and plate03.py. The files right03.py, paired03.py and spacing03.py handle line flow. The fixed rule samples are in register03.py. The early experiments assemble.py, choose.py and shared.py write obsolete versions of renderer modules. Leave them out of a rebuild.

This digital proof is the artifact for REQ-PPAUG-056. Production approval, human reading and the physical requirements remain separate.
