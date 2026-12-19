# Hypertext · Lettering and symbol checks

**15% remains the better starting size.** This review covers measurements and rejection tests for the 90 Words and 30 Lots. It produced no new cards. The folding guide still matches the Christmas artwork. All 16 Words with unresolved strokes and CHORUS remain on hold. Keep the earlier edition and the verified September comparison intact.

## What changed

The [layout audit](layout-audit.csv) has two rows per face. Read it alongside [the verification record](guide-match.json). Native measurements use the original 1024 × 1536 grid. Ribbon dimensions in the instructions use the 750 × 1050 print trim. A negative margin indicates a shortage. All upper bounds are exclusive. The two sizes refer to play text within a fixed trim. Every enlargement is uniform in both axes.

The earlier measurement sometimes included traces of the gold divider or isolated pixels above or below ABILITY. Five cards even used different starting heights at the two settings. Measuring the dark strokes through their middle corrects 56 targets at 15% and 53 at 20%. The same original measurements now govern both sizes on every Word. The earlier extra space remains available to protect the lettering. The reading-scale PDF contains original image samples and is unaffected. Do not use the prior numeric heading targets for future work. This is separate from the rejected substitute-type proof, whose widths remain invalid.

The main evidence is in run-03. Its 240 guides and measurements match run-02 byte for byte. test-01 predates the reward check. Measurements are frozen for review on the local review/ppaug-046-offline branch in whole-face-01/review at caf961ee. Only new files were added there. The source edition and prior limits remain pinned. The guide files are offline review instructions. They are unsuitable for direct submission.

## Where the uncertainty matters

* The original-word search found 600 occurrences across the 30 distinct strings involved in 48 disputed word positions. These are potential comparisons found by spacing and word order. Seven positions lack even a roughly width-matched comparison. Other cards can have different type sizes, ink and baselines. No occurrence provides replacement lettering. See word-controls.json.
* The darker core on HOVER is centered over the stem of the i, as in 14 clear examples. At eight darker cutoffs the core appears separate. At all four tested cutoffs from 156 up, its fringe joins the p. Keep the complete ink together. No cut or attribution follows from these measurements. contacts.json records the 22 locations on the 16 Words, including DESTROYER's bevel.
* The stress checks expand each affected word's clearance by one or two original pixels on all sides. They enlarge both sides of each disputed contact independently. They also increase the allowed horizontal registration error, round pitches up and leave at least four rows between nearby strokes. These are sensitivity scenarios, not measured manufacturing tolerances or statistical confidence limits.
* At 15% the earlier breaks survived the one-pixel test on 14 of 16 Words. The new four-line plans for CONFUSE and NAKED bring this to 16 of 16 under that assumption. They vary only the gaps between whole words. The smallest measured air is 4.25 rows. CONFUSE keeps “COMPLEXITY four or more” together. There are two and five spare rows respectively. Check NAKED's short second line for uneven spacing on a real face. A separate column-by-column check verified the reported distances in placements.json. The first exploratory search had the horizontal centering offset reversed. Its output was discarded. The corrected search checks its offsets against a separate calculation.
* At two pixels, MIGHTY's earlier four lines miss by seven rows. The best sampled four-line mixed gaps on CONFUSE and NAKED miss by eleven and two. These tests use distinct searches at each allowance. The early three-line alternative for CONFUSE has very narrow spaces and breaks the threshold phrase. MIGHTY has a narrow three-line alternative that breaks a phrase. Neither replaces the reading plan. No exhaustive optimality claim is made. At 20% the previous breaks survived on 12 Words at one pixel and eight at two. In the original 20% measurement NAKED and REMEMBER were already short by one and three rows.
* All 30 Lots still need new fold geometry for the reward ribbon. The original deck has 170 slots and 139 of 140 plus signs. CHORUS lacks the sign between its adjacent ADJECTIVEs in positions 4 and 5. CREATION keeps its brace under positions 6 and 7. The new screen verifies actual separator positions and both rewards. It uses the registered originals for 319 shape comparisons covering icons with corners, lower edges, grouped slots and braces. A comparison of a master with itself is a control only.

## Verification and limits

The wider test selection passed 250 tests and 52 subtests, with three deselections and three warnings. The keyword filter excluded one new metadata case containing “watermarked” as well as the two previously excluded cases. All 32 new tests were run separately, including that case. The two totals overlap. The offline return test rejected unchanged cards, bad guide links and fallback declarations in 24 cases. It uses temporary test metadata. No successful new image was available.

The optical checks can reject changed ink coverage, proportions, color, placement and spacing. Passing them cannot authenticate a font, read every word, or prove that a generator obeyed a prompt. The independent human comparison and full quality review still apply. Any survivor stays on hold. A real return must also pass the unchanged-frame checks. The package's usual Word process can repaint fixed fields. The usual Lot route lacks a matching original-first request and evidence contract. Neither ordinary route should consume the measurement files. The next step is an isolated, offline test of the complete package request and return, including the actual instructions after wrapping and the provenance of both image roles.

The book check compared 122 source and print pairs including both backs, 11 PDF image streams, 19 ability records, all 32 panels, 167 rule and layout checks, five negative controls and 29 findings. This applies only to the original Christmas set. REQ-PPAUG-046, 048 and 049 stay open. First obtain complete matching faces through the approved full-image process and match the two sheets again. Private-hand reading, one uncoached Chapter, and closure with all cards, both folded sheets and usual contents on the intended stock remain unobserved.

## Repeat from this directory

Use the recorded checkout with the unchanged neighboring studies. The verification commands only read those studies. Temporary extracted images stay under tmp. Run the wider tests with bash suite.sh. Repeat the full export only to a new directory using tools/check_spacing_precision.py with whole-face-01/run-01, whole-face-02/inspection-02 and the new directory as the three arguments.

    sha256sum -c --quiet SHA256SUMS
    diff -qr run-02 run-03
    python3 -B control_inputs.py
    python3 -B verify_edition.py
    source env.sh
    /home/cap/Code/Hypertext/.venv/bin/python -B refusal_checks.py

The measurements and tests are separate from the unchanged production kit. There have been no model calls, orders, physical tests, printing or new publication in this work.
