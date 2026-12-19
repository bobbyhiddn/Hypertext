# Hypertext private proof · Parallel 01

[Open the kit](Parallel-01/START-HERE.html) · [Downloadable copy](Hypertext-Parallel-01.zip) · [One-page size check](Parallel-01/Print-at-home/Check-one-sheet.pdf) · [Two-sheet guide](Parallel-01/Print-at-home/Hypertext-Folding-Guide-03.pdf) · [Home duplex backup](Paper/duplex/Hypertext-Parallel-Home.pdf)

This is the candidate for REQ-PPAUG-058, prepared on December 14, 2026 in New York. It assumes one family copy, two standard Poker Deck components, no box and a separately printed guide. The operator kept the final layout choice. The print and checkout steps are in [ORDER.txt](Parallel-01/ORDER.txt). Only the PNG files inside Parallel-01/Upload belong in a private game. The other folders are measurement or work files. The earlier stepped design stays archived.

## What the files establish

* The new layout uses the full width for the ability, a pair of verses and a pair of language notes. All 90 Words have identical divider positions. The source registers in ../print-prep-03/run01 and ../workbench-04 supplied the existing ink, artwork and symbols. The ability and movable Lot labels retain the 20% enlargement. The study lettering remains at source size. The Lots use the F20 treatment.
* The reference fit uses a 689 × 1034 face at (68, 45) on the 825 × 1125 canvas. The resulting number, type, rarity or series footer can fall outside [the printer’s marks](https://help.thegamecrafter.com/article/39-templates). The candidate preserves the size of the ink. It repositions blocks by integer amounts, taking rows from gaps and extending the border color. Three tight headings on SEED, FOREIGN and ONE use separate insets for the central definition and the side icons. The Word panel from rows 472 through 1006 stays pixel-identical to the measured Parallel build. The top marks detected in the export start at row 78 or later. The original back pixels match both registered backs. The decorative rules may appear uneven with cut drift. Check the series text especially closely against the blue line in the printer’s proof.
* BROTHER's final OT line moves one pixel down as a unit. All three dots passed at trim. FLOOD’s two lists use their existing line break after the second reference. Every OT and NT reference matches the data, including all eight on FLOOD. The registers also preserve the STONE duplicate removal and the prior contact separations. Human reading should cover those, the joins on CHORUS, CREATION’s small marks, the headers and footer. A digital check cannot establish physical readability.
* [Counts](checks.json) cover the 90 Word and 30 Lot records. The checks bind selected facts, pips, references, slots and joins to the earlier inventory and compare the registered pixels. They do not independently transcribe the source illustrations. The measured text, margins, positions and line breaks are in build01/*.json, margin02/position.json and the earlier source ledgers.
* [Print checks](Paper/verified.json) cover 240 placements, 30 rulers and the change of backs on sheet 12. The guide check compares 19 abilities and 11 illustration crops to the current faces. The guide is a separate four-page PDF. Printed readability, an uncoached Chapter and closure of the full box with both folded sheets remain open. Nothing in this candidate establishes upload, payment, shipment or delivery.

## Verify

Run these commands from this directory on the original workstation. The recheck reads the sealed files. The viewer test exercises navigation and back assignments in Node. A visual browser test was unavailable. The printer’s own preview is authoritative.

    sha256sum --quiet -c DELIVERY.sha256
    python3 -B recheck.py
    python3 -B scan.py margin02
    diff -qr build01 build02
    diff -qr margin02 margin03
    node viewer-test.cjs

To repeat the entire build, copy the Python, CJS and template sources to a new private sibling folder of this one. Copy Parallel-01/ORDER.txt into the corresponding new folder as well. Keep the original sibling source folders and the Christmas checkout in place. Leave the historical survey, adapt, parallel, integrate and finish_layout scripts out of a rebuild. The final modules already contain those changes. Do not run the trials into a verified build.

    python3 -B rebuild.py build01
    python3 -B rebuild.py build02
    diff -qr build01 build02
    python3 -B placement.py margin02 build01
    python3 -B placement.py margin03 build02
    diff -qr margin02 margin03
    python3 -B scan.py margin02
    python3 -B scan.py margin03
    python3 -B pack.py
    python3 -B setup_paper.py
    python3 -B paper.py
    python3 -B quick.py
    python3 -B start.py
    node viewer-test.cjs
    python3 -B seal.py
    python3 -B recheck.py

Runtime dependencies include the local proof sources, Pillow, ReportLab, Python, Node and Poppler. Versioned print files remain separate from the repository, the ten studies and the earlier backups.
