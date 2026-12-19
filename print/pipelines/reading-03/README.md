# Hypertext · Reading proof 03

[Open the local card viewer](index.html) · [Try Hand A](hands01/Hypertext-Hand-A.pdf) · [Fold the guide](../illustrated/fold-03/first/Hypertext-Folding-Guide-03.pdf) · [Observe a Chapter](../christmas-2026/checks/playtest-review/coverage/Hypertext-Table-Test.pdf)

Open `/home/cap/deliveries/hypertext/reading-03/index.html` directly on this computer. Keep the folder beside the other Hypertext deliveries. The page reads local files and links to the six large PDFs in their original folder. It opens with MIGHTY. Choose a card by number or name. Switch between +15% and +20%, or tap the picture to swap any two versions at the same detail position. On a phone use the Original, D, E and F buttons. Only a measured print can establish physical size.

## Start with one sheet

Hand A contains seven different Words and the public Lot CREATION. Each of the six alternatives appears on one Word. One Word is the original Christmas control. Leave the key closed until the reader has tried the cards.

1. For a paper test use landscape US Letter at 100%, short-edge duplex. The two-inch ruler should measure 50.8 mm. Hold the sheet to light before trimming. Use the front tick marks. Confirm a 2½ × 3½ inch card and check the four edges on both sides.
2. Hold the seven Words privately in normal table light. Put CREATION face up. Have the reader identify who acts, what happens, the upper-right cost, the dots, both references and the bottom line. Note the card name and any missed word, mark, glare, hesitation or help.
3. Open the key in **Try a hand**. If one layout looked difficult, find that same card in another hand with a different layout. Hands A–G rotate every card through the six variants and the control. Position changes too. A repeated card may become familiar. A single pass cannot isolate the effect of a layout from the difficulty of its card.
4. Inspect the fine brace on CREATION. Look at the lowest rule on REMEMBER, the last pair of capitals in LORE on DESCEND, Tower on ARK, the dot over i on HOVER and all three facts on STONE. The corrected STONE removes an extra “they” present in the Christmas control. Some overlapping letter shapes use [intact lettering from the same edition](../format-preview/deck-05/README.md).

## Choose a deck to test

| Layout | Word ability | Lot rewards | +15% | +20% |
| --- | --- | --- | --- | --- |
| D | Title band | One ribbon | [D15](../format-preview/matched-01/print01/Hypertext-D15.pdf) | [D20](../format-preview/matched-01/print01/Hypertext-D20.pdf) |
| E | Stacked steps | Stacked | [E15](../format-preview/matched-01/print01/Hypertext-E15.pdf) | [E20](../format-preview/matched-01/print01/Hypertext-E20.pdf) |
| F | Read the left column first | Two columns | [F15](../format-preview/matched-01/print01/Hypertext-F15.pdf) | [F20](../format-preview/matched-01/print01/Hypertext-F20.pdf) |

Use one complete set, with its matching guide. Set aside all trial hands. Pages 1–2 of a deck check the first eight cards and backs. The full deck takes 15 sheets. The learning text stays at original size, with three facts per Word. The original Word and Lot backs are retained.

The [guide assembly notes](../illustrated/fold-03/README.md) cover both folded packets. The observer keeps the answer key separate. Let players run one uncoached Chapter. Record the first problem, any help and the score. Mark steps that never happened as unobserved. With all 120 cards and usual contents in the box, try both folded packets together on the intended stock. Observe whether it closes without pressure. A loose sample cannot establish this.

## Recheck the files

The [paper checks](hands-check.json) include 112 extracted image placements in seven duplex PDFs and 14 scale bars. The [view checks](views.json) cover the recorded text and symbol bounds of all 720 variants. Lots have separate reward and slot windows. The [local Chromium test](checks/browser.json) covered 840 distinct images, 240 comparisons, 25 links, the observer key, touch controls, 12 viewport widths and zero outside requests. The [guide checks](../illustrated/fold-03/together.json) cover all six decks. Other browsers and actual paper results remain open.

Run `sha256sum --quiet -c SHA256SUMS` here to check this folder. Run `bash verify.sh` to check the associated decks, guide, original controls, trial sheets, screen views and saved delivery. Fresh hand builds use unused suffixes, for example `python3 -B hands.py hands03 hands04`, then compare each against hands01 with `diff -qr`. Earlier proofs stay intact.

These are private playtest files. No size, layout or production edition has been selected. Reading, play and box observations belong in a separate record so the tested files remain identifiable.
