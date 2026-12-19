# Archive

Material kept for the record. Nothing here is used by the package or the tests.

## legacy

Files that existed only on the retired local Git server (`hermit-legacy`), from history before the
August 2026 squashed baseline: earlier card and Lot templates (`templates/card`, `templates/lot`,
`templates/lots`), template palettes and prompts, three template documents and two matrix-building
scripts. Where two old branches held different versions of the same path, the second copy carries the
source commit in its file name.

Earlier operator-review experiments from that history (about 600 MB of trial renders) were not
carried over.

## evidence

Verification records: the September template-package receipt and recovery archive for Git submission
27, and the December 2026 accounting inventory (`hypertext-accounting-20261219`), which lists every
file that was found only outside GitHub, with its source and hash.

## pending/lot-template-authority

Unmerged work on Lot template authority: a hash-bound review gate for the three canonical Lot
templates, with tests and `docs/lot-template-authority.md`. It is kept as a patch because merging it
blocks all Lot rendering until an attributable review record for `templates/lot/v002` exists.

The patch is based on commit 66980122. Its `lots/generation.py` and `lots/renderer.py` changes overlap
the December Nano Banana 3 changes and need a manual merge. The patch passed its own tests (332) on its
base.
