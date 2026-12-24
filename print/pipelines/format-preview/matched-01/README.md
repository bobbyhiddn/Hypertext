# Hypertext · Full decks for reading tests

These six full-size files let you compare the same 120 cards. Each PDF is about 180 MB. You can open one at a time. Use the first and second pages of a file to check the front and back of eight cards. The first row includes MIGHTY and SCATTER. STONE is last on that sheet.

| Layout | +15% | +20% |
| --- | --- | --- |
| D · One title band | [D15](print01/Hypertext-D15.pdf) | [D20](print01/Hypertext-D20.pdf) |
| E · Two stacked steps | [E15](print01/Hypertext-E15.pdf) | [E20](print01/Hypertext-E20.pdf) |
| F · Two columns, left first | [F15](print01/Hypertext-F15.pdf) | [F20](print01/Hypertext-F20.pdf) |

## Paper setup

Each file holds 15 landscape Letter sheets. Odd pages are fronts. Even pages are backs. Use actual size at 100% with short-edge duplex. Compare the check line to two inches and one trimmed card to 2½ × 3½ inches. Hold the sheet up to light to check registration before cutting along the outer front ticks. Sheet 12 is the crossover. It has two Words followed by six Lots, with the first row reversed on the back. Use one consistent set for table play. No stock, final size increase or layout has been chosen.

The art, pips and both backs use the existing edition. The percentages apply to the ability heading and body on Words and the rewards and slot lettering on Lots. Learning type keeps its original size. There are three facts per Word, none on Lots. STONE follows the record at the original extra “they”. CHORUS has its fifth plus sign back. For a short physical inspection include REMEMBER at the bottom rule, HOVER at the dot over i, CREATION at its fine gold brace, DESCEND at LORE, and ARK at Tower. See [lettering notes](../deck-05/README.md) for all four cases with matched letters from other abilities.

## Evidence

The catalogue binds each reading proof to the card record, original print, unchanged trim dimensions and two equal builds. It uses box-02 for MIGHTY, SCATTER and STONE, deck-03 for REMEMBER, NAKED and the thirty Lots, deck-05 for the thirteen contacts and edges plus DISCORD, and deck-04 for the remaining Words. It checks the 270 facts, 170 slots and 140 joins in each set. The revised DISCORD D keeps “from your hand” together. The print sets share the original Word and Lot backs. The guide and physical observations have separate checks.

Run the following here with Python 3 and bytecode disabled. Choose a new numbered output folder to rebuild. The audit compares the supplied twins. Its output records image checks, page counts, position and reverse mapping. The content and press checks are for a private playtest. Actual reading, an uncoached Chapter and closure with all contents and both folded sheets require observation.

    python3 -B catalogue.py
    python3 -B sheets.py print03
    diff -qr print01 print03
    python3 -B audit.py
