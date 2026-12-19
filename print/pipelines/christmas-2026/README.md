# Hypertext • Christmas table set

Family playtest edition, 12 December 2026. This set uses the existing Babel Alpha artwork. The [September playtest notes](Play-notes.md) are incorporated into separate teaching aids. The deck and rules remain the same. Paper legibility is still unconfirmed.

**For a first game**, use [Keep BUILD or use it?](Hypertext-First-Turn.pdf) after setup. Read the practice hand together without changing the deal. Turn the page over for card text, Redeem and scoring. Print on two sides, flipping on the long edge, or use two single-sided pages.

**Before printing the deck**, try [three sample cards](Hypertext-Print-Check.pdf) at actual size. Keep this sample out of the deck. It reuses the exact images from the home sheets.

## At the table

1. Print [the table guide](Hypertext-Table.pdf) on US Letter, single-sided. Pages 1 and 2 teach the game. Page 3 scores three Chapters. Cut the six pencil trackers and two Wreaths from page 4.
2. If you already have the Babel cards, check for 90 Words and 30 Lots. Use the printed chapter points and read each Portion value as visitor first and owner second. The five- and six-card Lots give 1/2 Letters. The seven-card Lots give 2/3.
3. If you need cards, choose **one** download below. Print US Letter landscape at actual size (100%). On your first sheet check the inch mark with a ruler, check both edges of the text and cut a sample to 2½ by 3½ inches. Confirm that hidden cards cannot be identified through their backs.
4. Start with three Chapters for two to six players. Use one set of Words, one set of Lots and pencils. For Standard play six Chapters. For Epic play twelve. If seven or more play, the rules call for a second 90-Word set and only one Lot deck. The supplied sheet and the simulations cover two to six.
5. Open [the searchable reference](Hypertext-Reference.html) in a browser, even offline. Search by number or name for larger ability text. The rulebook below the index includes exceptions and tie play.

| Choose one | Print settings | Contents |
| --- | --- | --- |
| [Faces](Hypertext-Faces.pdf) | Single-sided. Use opaque sleeves with backing cards. | 16 pages. Words 1–12 and Lots 13–16. |
| [Duplex](Hypertext-Duplex.pdf) | Double-sided. Flip on the short edge. Cut from the front. | 32 pages on 16 sheets. Words 1–24 and Lots 25–32. |

Both layouts have eight slots per sheet. Leave the six unused spaces on the last Word sheet and two on the last Lot sheet blank. These are home print files. The print service masters retain their bleed in the project.

## Rulings in this edition

The shared Chapter Lot can make another Page for each complete match during Grace. Each Portion continues to pay each person once per Chapter, with trades and replacements resetting that Lot. Score only Pages still in play. Collect any waiting Words on reset and deal one face-up Portion per player.

## What was checked

* The printable faces and backs matched the current masters for all 122 files. The Word images matched their saved passing visual checks. The original Lot inventory predates two art repairs. Creation and Revelation match the repaired files recorded in Git. The [current inventory](checks/deck.json) includes their actual digests.
* All 120 front positions in the single-sided PDF and all 240 front and back positions in the duplex PDF were rasterized and matched against the deck. The blank slots are mirrored. The embedded card images are 750 × 1050 pixels at 300 dpi. An actual printer and a family playthrough still need testing.
* Word and Lot data exported from the tabletop source match the Lua game byte for byte. The game passed 100 rule checks, a separate repeat-Page Grace endgame, all card resolutions, determinism and card conservation. All 85 simulated games finished across two to six seats, including 50 Quick, 25 Standard and 10 Epic. These simulations test completion and rules. They cannot tell us how the family will experience the game.
* All 90 ability texts and 30 Lot recipes are in the searchable reference. Its search tests run against the data and script outside a browser.
* The [offline package tests](checks/package-final.txt) had 296 passes, 11 skips and no failures. Nine checks lacked historical archives and two lacked earlier proof packets. All 20 Word templates passed their integrity checks.

The [new comparison](checks/september/Comparison.md) separates two proposed rule changes and examines stalls. It also found an empty-hand tiebreak error in the digital game that the earlier completion checks missed. Use the table guide's first-match rule. The comparison tests that ending in isolation. The [first turn](checks/september/teach.txt) and [supplementary PDFs](checks/september/verify-aids.txt) passed their checks.

## Image generation

The local Christmas branch uses [Google’s Nano Banana 3 model](https://ai.google.dev/gemini-api/docs/models/gemini-nano-banana-3) for new Word and Lot images. Google’s [image guide](https://ai.google.dev/gemini-api/docs/image-generation#aspect-ratios-and-image-size) gives the native portrait size of 1664 × 2496 for 2K at 2:3. The package skips interim images, checks the final image and saves a 1024 × 1536 PNG. Manual overrides remain available. Text and grading still use their own settings.

Verification used offline responses. No paid generation or fresh art review took place. New Lots use the size-specific template and print visitor and owner values in the order above. This is a local review branch. The existing deck, main branch and scheduled jobs remain unchanged.

The local source is in /home/cap/Code/Hypertext/.worktrees/christmas-2026 on christmas-2026-nano-banana-3. Image changes are in c1ca7d0f and rule and trim checks in bdcf901f. The digital comparison used Hypertext-Game c23a33e. The checks folder holds the branch patch, builders, inventories and test results.
