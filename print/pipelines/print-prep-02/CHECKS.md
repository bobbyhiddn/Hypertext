# Reproduce the private proof

The two runs represent the same design. Open [the review index](Open.html) or [the deck](press01/Hypertext-Christmas-Proof.pdf). The files under run01 are full faces in native, bleed canvases in frame, and 300 ppi cut cards in trim. Each front has a placement record in checks. Word keys start with w, Lot keys with l. The 000 files are the backs. The two backs are exact copies and use their original file metadata. The PDF placement sets the output size.

## Verify the saved set

Run from this folder on the same host with the existing Hypertext checkouts and proof inputs. The two builds and print files can be checked without rewriting anything.

    sha256sum --quiet -c SHA256SUMS
    diff -qr run01 run02
    diff -qr press01 press02

The source inventory is in [print-prep-01](../print-prep-01/source-check.csv). Its count of 86 missing layouts describes the starting material. The two review runs here cover those 86 cards. [Cards](cards.csv) lists all 120 current trims. The build first checks the inventory against the Christmas checkout, the separate read-only source copy, game records, selected facts and registered lettering. The original proof and guide directories stay read-only. No web access, font synthesis or image service is used.

## Fresh local test

Use unoccupied numbers. These commands write test directories and a new verification file in this folder. They leave the two supplied runs intact. Use the existing Python 3 environment with Pillow, ReportLab and Poppler.

    python3 -B edition.py run03
    python3 -B edition.py run04
    python3 -B press.py 03 04
    python3 -B verify_print.py 03 04
    diff -qr run01 run03
    diff -qr press01 press03

The review reports refer to runs 01 and 02. The following scripts reproduce them in place. Run the integrity check again afterward.

    python3 -B inspect_set.py run01
    python3 -B measures.py
    python3 -B regress.py
    python3 -B review.py
    python3 -B release_check.py
    sha256sum --quiet -c SHA256SUMS

## Reading the records

* The reader checks source digests and original raster masks. It does not transcribe text with OCR. Original casing, word order and the run masks are tied to the existing records. The retained MIGHTY register differs from the older F20 register by one original ink sample on “your”. The test checks that exact difference. MIGHTY’s ability measurements also live in the [parchment study](../format-preview/mighty-parchment-01/first/checks.json).
* The fitted Words use the registered components at full learning size. The program searches column widths, complete lines and paragraph breaks. It tries intact joins at the original width when verse lines touch. The two original language lists remain paired. The controls allow neither replacing text with fonts nor falling back to a previous Word design. Some runs contain several words. The data in a verse fragment can name the whole verse. The source masks and coordinates identify the visible fragment.
* The four original study files are held to byte identity. [Their distances](clearance-review.csv) are recorded separately. They have tighter spacing and cannot also pass an unchanged-spacing requirement as they stand. The other 86 records store the tested distances in the spacing field. This proof retains those four studies for comparison and holds the order.
* The retained Lots were rebuilt and compared with their earlier individual records. The physical back of each card is paired by reflecting the column in each row. The document check extracts the embedded RGB data, measures the vector coordinates and renders each ruler at 300 dpi. The four-page guide is unchanged and linked separately.
* The work directory retains earlier probes and a failed comparison of PNG metadata for diagnosis. The final checks compare dimensions, mode and RGB bytes independently of metadata. They verify print resolution and source file identity separately. Only the paths in the index are review material.
