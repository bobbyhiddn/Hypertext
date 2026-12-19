# Hypertext card comparison

[Open the comparison on Shore](http://127.0.0.1:7778/hypertext/) or start with [Sodom](http://127.0.0.1:7778/hypertext/#w038). Published on 12 December 2026 as `hypertext`, revision `cd6f998bcb59f6d90ed412e53e15bafa`. The request is recorded as REQ-PPAUG-043.

## What you see

The September print files come from Hypertext revision `66980122`, before the 14 September frame change in `49bdd0e0`. The Christmas files match the hashes in the Christmas kit’s `checks/deck.json`. The builder verifies both sets of masters, takes the 750 × 1050 crop at (37,37) from each 825 × 1125 image and uses a common zoom and position for each pair. These are screen previews. Use the Christmas PDFs to judge a physical print.

The seven featured pairs use 750 × 1050 WebP. The other 115 pairs use 560 × 784 AVIF. Both formats are compressed. The library includes 90 Words, 30 Lots and two backs. Search by name or number. In Slider view, tap a print name to show that whole print. Tap it again to restore the divider. Drag a magnified card to pan both prints. Use / to search, left and right to step through cards, + and − to zoom, and 0 to reset.

## Build and check

Run these from `/home/cap/deliveries/hypertext/format-preview` with the Christmas worktree and Git LFS objects in place. Only `site/` goes to Shore. The manifest `paired.json` and all checks stay here.

```sh
nice -n 19 python3 build.py
python3 check_files.py local
export PLAYWRIGHT_BROWSERS_PATH=/home/cap/.hermit/primes/.workspaces/cap/beltbattles-artcat/ms-playwright
nice -n 19 node verify.mjs
```

Read the current Shore revision before updating the owned static app. After publication, compare the served files and test the browser controls again.

```sh
python3 check_files.py served
cmp checks/local.sha256 checks/served.sha256
nice -n 19 node verify.mjs http://127.0.0.1:7778/hypertext/
nice -n 19 node inspect.mjs http://127.0.0.1:7778/hypertext/
```

The published 251 files total 7,903,155 bytes. The two sha256 manifests matched. The browser decoded all 244 images and exercised search, filters, card changes, both zoomed views, linked panning and the slider. Both modes fit all 11 tested screen sizes. See `checks/served.json` and `checks/start-1366.png`.
