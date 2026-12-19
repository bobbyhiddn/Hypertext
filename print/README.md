# Print

Everything used to produce and stage physical copies of Hypertext. Until December 2026 this lived
only in delivery folders on one machine (`~/deliveries/hypertext/`). It is collected here so the
printed edition can be traced and rebuilt.

## edition-2026-12

The December 2026 private family print ("Towerfall", blue box), as staged on The Game Crafter on
2026-12-19.

- `upload/` holds the 222 image files sent to the printer: 90 Words and their back, 30 Lots and their
  back, 22 Hebrew and 24 Greek letter chits, the Blue Small Stout Box and tarot insert, four tarot
  folios and the bullseye chit.
- `Image-checks.csv` records every printer slot with its expected file and SHA-256. All 223 slots
  matched these files when this folder was assembled. The editor re-encoded 191 of them; those
  were checked pixel for pixel.
- `Staging-20261219.md` and `Chromium-staging.md` are the staging reports. The editor listed $54.23 per
  copy. Shipping, tax and delivery date were not confirmed.
- `printer-component-list.txt` and `ORDER.txt` are the component list and order notes.

No order has been placed from this repository. Proofs are reviewed and the order is placed by the owner.

## pipelines

The source code, configuration and notes from each delivery folder, kept in each folder's own layout
so the scripts still run relative to one another. Folder names carry their dates.

The edition above came from:

| Part | Built by |
| --- | --- |
| Word fronts | `parchment-20261215` (`run_words.py`, `layout.py`, `render_parchment.py`) |
| Lot fronts and backs | the Christmas print paths, `print-prep-03` and `christmas-2026` |
| Box, insert, chits, folios | `towerfall-blue-20261219`, with `stout-20261219`, `letters-20261219`, `poker-folios-20261219` and `tarot-folios-20261219` |
| Printer staging and checks | `private-order-20261219` |

Left out on purpose: generated per-card check records, run logs, trial renders, rendered proofs,
browser profiles and caches, and nested Git checkouts. The scripts regenerate the records. The
rendered images other than the final edition remain on the build machine.
