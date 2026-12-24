# MIGHTY at hand size

Open **first/MIGHTY.png**. The three cards share the same Christmas trim at 750 × 1050 pixels. The page labels are outside the cards. This is a single design comparison for REQ-PPAUG-046, 052 and 053. It records no decision about the deck and no paper observations.

* The original is the Christmas print trim, checked against the September frame fit.
* The center card gives the ability a full-width panel 281 source pixels deep. It keeps the two sentences in distinct groups across five lines. All three facts move together. The two verses sit over their language notes at the foot.
* On the right the whole ability runs down one 596-pixel column in ten lines. Genesis and the Hebrew notes share the upper right. Luke and the Greek notes share the lower right. The three facts stay at the foot.

The ability heading and every word use a uniform 1.20 scale in both directions. The embedded language notes, accents, references and verse fragments move without resizing. Each version preserves the full fact panel as a single piece. No card fonts are installed or used for the lettering. The ability uses the original raster. At three contacts between lines the six touching letters use intact examples from this same ability, recorded in measurement.json. An extra source pixel belonging to the descending y in “your” is included where that stroke reaches the rule. The original on the left stays unchanged.

The layout reuses the pinned word measurements in template-02 and the existing verse boundaries in box-02. The new geometry is in anchor.py and compose.py. On the wide card the facts move up 318 source pixels. That offset preserves the gap at print scale. The checks measure clearances, contrast and stroke coverage on the source and print grid. They do not measure ease of reading in a person's hand.

For a fresh local comparison run `python3 -B comparison.py repeat` from this directory with the original source tree and the recorded Python and Pillow versions. Use a new folder name. Compare it with `diff -qr first repeat`. The two stored runs are byte-identical. The checks also deliberately break wording, an accent, a reference, trivia, spacing, the play text, the artwork and the final print image. All eight faults must be detected in each layout. Run `sha256sum -c SHA256SUMS` here to verify the saved study.
