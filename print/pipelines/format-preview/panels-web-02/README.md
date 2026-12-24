# Hypertext | Compare text boxes

[Open the box viewer](http://127.0.0.1:7778/hypertext/panels.html#w003-15). MIGHTY opens as a compressed preview. Choose **Compare the exact print images** and open an unchanged PDF from chat. The local comparison stays in the tab. Opening another proof replaces it. Refreshing clears it.

* Boxes covers SCATTER, MIGHTY, STONE and PENTATEUCH.
* Fit covers REMEMBER, NAKED, CHORUS and CREATION.
* Panels recalls the earlier A/B/C study. Some reference gaps tightened in that study. Use the current D/E/F studies for learning spacing.

Both gains work in all three sets. Switch between Full card, Play text and Learning. On phones use the original and letter buttons to compare at equal width. The PDF ruler gives the physical reference. A screen comparison cannot establish physical fit.

## Publication and testing

publication.json records the guarded update. All 258 earlier files remain intact including 244 card images. Three additions bring the copy to 261 files, 8,388,281 bytes. There are 327 bytes free. Use the direct link for the new page. Older print and lettering pages keep their original links.

assemble.py checks the six PDF digests and maps embedded images into recorded print order. The automatic preview uses compressed MIGHTY ink and approximated frame geometry. Exact mode uses the full decoded RGB images. The page checks the chosen file length and SHA-256 before decoding and uses the built-in deflate implementation.

Run here with the browser path from format-preview/README.md. assemble.py rebuilds the site locally. Run publishcheck.py local to verify retained files and create checks/local.sha256. Run publishcheck.py served to compare live bytes. Run inspect.mjs, links.mjs, verify.mjs, test.mjs, full.mjs and sample.mjs with node, first without an argument and then with http://127.0.0.1:7778/hypertext/ as the argument. The earlier comparison checks cover the 120 faces, both backs, redirects and phone navigation.

full.mjs verifies all 96 images from the six files. It checks for requests during import, rejects a one-byte change, tests phone controls and checks each size. compare.py local and compare.py live measure the compressed views saved by sample.mjs. For 46 regions per variant the check looks for neighboring dark ink within two pixels and measures contrast and error. It checks the surrounding area for changes. These tolerances apply only to the automatic preview. Exact mode must match every RGB pixel. Checks ran in Chromium with the Shore sandbox. Other engines and a printed hand remain untested.
