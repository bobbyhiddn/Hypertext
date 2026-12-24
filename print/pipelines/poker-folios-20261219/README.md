# Hypertext · Two Poker Folios

[Printer package](Hypertext-Poker-Folios.zip) · [Phone reader](Hypertext-Read.pdf) · [One-sheet test](Hypertext-Fold-Test.pdf) · [Folded sizes](Hypertext-Folded.jpg) · [Upload and folding instructions](START-HERE.txt)

The blue guide teaches setup, one Pentateuch example and four turn stages. The green guide covers costs, Grace, scoring, the next Chapter, ties and selected ability rulings. The score chart is on the outside. The guides condense the Christmas Babel Alpha rules. Keep the longer reference for additional card examples.

## Verification

The two retained guides from the December 19 request are the geometry source. Their hashes and the four output records are in [verified.json](checks/verified.json). The PNGs use the original Parchment artwork and the Pentateuch symbols from the Christmas set. The illustration sources, text positions and font sizes are recorded in [layout.json](checks/layout.json). The older deck and two-sheet guide remain available separately.

Run the following from this directory with the local Hypertext sources, Pillow, ReportLab and Poppler available.

    python3 make.py
    python3 proof.py
    python3 verify.py
    python3 folded.py
    python3 package.py

The comparison renders the PDFs at 300 ppi. It checks every panel against the corresponding upload image, the orientation after a short-edge turn, the order of the folded layers, the two template digests, the guide artwork sources and all 122 inventory files. PDF images use high-quality JPEG for reading. The printer package keeps the four PNGs lossless.

This is a digital proof. A physical cut, reading at the table, an uncoached Chapter and closure of the packed box remain open. Related earlier playtest work is documented in [Folding guide 03](/home/cap/deliveries/hypertext/illustrated/fold-03/README.md).
