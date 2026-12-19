# REQ-PPAUG-036 release-input verification — recovered canonical inputs (2026-09-21)

Bounded continuation of REQ-PPAUG-036 only. Project `851b5281b2414382` remains
in review; phase was NOT advanced. Completed review `fa43ed3660a66731` was NOT
touched with `finish_git_review`. No new git submission was created.

## Holds and prohibitions preserved

- Automation pause preserved; no schedule enablement.
- Human visual-approval gates preserved; no visual approval claimed or granted.
- Isolation preserved: product checkout and controller DB were not mutated.
- Promotion holds preserved: `persistence-manifest.json` review gate remains
  `REQ-PPAUG-006 / isolated-pending-human-review / default_branch_merge_authorized: false`.
- No paid image generation, no image changes (byte-identical hydration only),
  no branch deletion, no external publication, no Hermit rebuild.

## Exact revisions and paths

- Recovery archive: `/home/cap/evidence/submission-27-recovery/canonical-inputs.tar.gz`
  SHA256 `b578f31b252c83381bc9e9c21562e50e4a9cd23e56a8e3b8eb528b78460a5e2f`
  (computed == `receipt.json:archive_sha256` == task-claimed value).
- Receipt: `/home/cap/evidence/submission-27-recovery/receipt.json`
  (`submission: 27`, `candidate: c3f7a88db67edb36e1758506851a83bda2ae61c1`).
- Local product checkout: `/home/cap/Code/Hypertext` at
  `49bdd0e01481a5a3f9e3c36dc99cb019065ae1f9` (branch `main`, clean).
  `tools/verify_template_package.py` there: PASS (see below).
- Candidate: `c3f7a88db67edb36e1758506851a83bda2ae61c1` exists read-only in
  controller cache `/home/cap/.hermit/primes/cap/gitflow/repo-6.git`
  `refs/hermit/candidates/27` (ref mtime `2026-09-10 11:31:18.527069675 -0400`,
  unchanged before/after this task). Candidate object is ABSENT from the
  product checkout (`git cat-file -t c3f7a88` in
  `/home/cap/Code/Hypertext` fails; `merge-base --is-ancestor` invalid).
- Task worktree: `/home/cap/.hermit/primes/cap/task-worktrees/c61c747bffb9c9b7`
  at `66980122d7c864e360400732300d23cdf3cca7b6`, clean, no diff, no commit.
- Isolated checkout: `/tmp/ppaug036-cand27`, created read-only via
  `git --git-dir=/home/cap/.hermit/primes/cap/gitflow/repo-6.git archive
  c3f7a88db67edb36e1758506851a83bda2ae61c1 | tar -x -C /tmp/ppaug036-cand27`.
  No `git clone`, no `worktree add`, no fetch, no ref update; controller ref
  content and mtime verified unchanged after extraction.

## Archive and manifest validation (all PASS)

- Archive member count: 24 (20 templates + 2 repair PNGs + 2 manifests).
- Every member SHA256 and size matches `receipt.json:files` (recomputed from
  tar bytes; 24/24 OK, listed below).
- `templates/card/v001/composed/manifest.json`
  SHA256 `bb0f6beabbff74f76789cfa73a81ce032f80b5cbfb36af907857497e2bf368d3`
  (size 21221) — matches receipt, verifier constant
  `EXPECTED_SOURCE_MANIFEST_SHA256`, and candidate evidence.
- `templates/card/v001/composed/persistence-manifest.json`
  SHA256 `52ce09065aac6fb2f6112a15a1abf245b493f9eaf5f61502da6dd679a55207ef`
  (size 17109) — matches receipt.
- Both manifests in isolated checkout (from `git archive`, pre-hydration)
  already had these hashes; hydration overwrote PNGs only.
- Candidate code identity in isolated checkout:
  `package/hypertext/cards/template_matrix.py`
  SHA256 `f1bfedf146bb1b8269e66fb934c0f1f64f93bba3d310f82ceacf0960f3566ee6`
  (== `git show c3f7a88:...` bytes); contains `CANONICAL_PAIRS`,
  `CANONICAL_MANIFEST_SHA256=bb0f6b…`, and symlink rejection.
  `tools/verify_template_package.py`
  SHA256 `3adc0d90af9c3facc64132c892ad5b0dfbfb7e968f57d5c8798617869eb3ded6`
  (candidate version with unhydrated-LFS error).

### Hydrated files (22 PNGs, each verified pre-write vs receipt and post-write on disk)

- `templates/card/v001/composed/noun/common/template_1024x1536.png` `d9dbc819cb1d963adb2574ba292cf13d2e64885a413567a83da87f5ed67a254c` 1401126
- `templates/card/v001/composed/noun/uncommon/template_1024x1536.png` `68b5951a611abfed17d3814770723eb20914e5ef79bc2fb2aa0fb0106b0ced8b` 1421846
- `templates/card/v001/composed/noun/rare/template_1024x1536.png` `0a9ad85d862281583981f86b04ec4c90cbf2738500d930762632c4a3a5a5217b` 1403007
- `templates/card/v001/composed/noun/glorious/template_1024x1536.png` `6fa24f3e93f2065d3252d8065e3667bc603fa03202f31d5c753dacf4557a943d` 1406947
- `templates/card/v001/composed/verb/common/template_1024x1536.png` `48ca45941cf940576a7604c6c9ac86289335e9ba0062e802f571f0ac51f6aa1a` 1401384
- `templates/card/v001/composed/verb/uncommon/template_1024x1536.png` `1e6872702773b4628b2cd72712e83f00e2461d6af0e0d72b3c6244ff717832a7` 1421915
- `templates/card/v001/composed/verb/rare/template_1024x1536.png` `1c73f6ea5a1860045c00ed6319723c5953d197caa8e476681783e62df302d5a4` 1403425
- `templates/card/v001/composed/verb/glorious/template_1024x1536.png` `fe95ed40ea2c5a7943d8a3de8706903fe059f2b62d2b4783b3f770b5aba9561b` 1407224
- `templates/card/v001/composed/adjective/common/template_1024x1536.png` `93daa0a327ad2d788158a496ef8d4b94ecd72ce9d0c2ac20236c416df694628c` 1403685
- `templates/card/v001/composed/adjective/uncommon/template_1024x1536.png` `2a38564a595114783d989319870cc6b12f5196a60f172f7add3c059cc24e26f9` 1424112
- `templates/card/v001/composed/adjective/rare/template_1024x1536.png` `f370ec2cd0ff6e963458fc7078139809524af6cbc87f9852b22189b42eac257e` 1405917
- `templates/card/v001/composed/adjective/glorious/template_1024x1536.png` `b4775d0b0fb015a6fb2c9d80135660cfb2904ebb283e43a8a7bf9c733752648a` 1410058
- `templates/card/v001/composed/name/common/template_1024x1536.png` `70a9ebbc633fc5d8b8ff5c6401cad953f9e65a0a7cb717ff2b578d8d93c30151` 1400425
- `templates/card/v001/composed/name/uncommon/template_1024x1536.png` `1cd1dd587117e4ede8f41bc9e0ca6d3a6bdf762cb75fccb4f3fd912b1ca74275` 1421383
- `templates/card/v001/composed/name/rare/template_1024x1536.png` `b0a5bf162c5d584ddce1cc8b89ad6c262fb4313582b16765fa0ff4fec8a582c1` 1402504
- `templates/card/v001/composed/name/glorious/template_1024x1536.png` `717a18d2227f0730cb588773b31e6059d89b11656946219750def86693a917bb` 1406423
- `templates/card/v001/composed/title/common/template_1024x1536.png` `7a959dbbdc483bc0b27b1de85bda918607ffb260b448c3a4e0e4bf967f65a7ed` 1421030
- `templates/card/v001/composed/title/uncommon/template_1024x1536.png` `20fea69f53f657a6b605613266439230a46b71959215323df79a25f8f038a59f` 1419616
- `templates/card/v001/composed/title/rare/template_1024x1536.png` `b73757ef5a74c2ec4c80360341d355056b61225d8007bda9c13a5ded284c8064` 1421946
- `templates/card/v001/composed/title/glorious/template_1024x1536.png` `9871609e71da0f85f8846d0490cc9e0083c9fdf6c4aa9084613bdef85a48a260` 1424008
- `templates/card/v001/composed/repair/title-type-label-witness.png` `7a959dbbdc483bc0b27b1de85bda918607ffb260b448c3a4e0e4bf967f65a7ed` 1421030
- `templates/card/v001/composed/repair/uncommon-rarity-word.png` `c7a285382b86584d134e0c47c0f348ee7f3cde2731aab2370e7e77c0ac65fe67` 7192
- Total hydrated PNGs: 22. Spot-decoded sample
  `noun/common` = PNG 848x1264 8-bit RGB non-interlaced (matches manifest).

## Checks rerun

Python used: `/home/cap/Code/Hypertext/.venv/bin/python` (pytest 9.1.1)
with `PYTHONPATH=/tmp/ppaug036-cand27/package` and `cwd=/tmp/ppaug036-cand27`.
Import verified as `/tmp/ppaug036-cand27/package/hypertext/cards/template_matrix.py`
(`CANONICAL_SHA bb0f6b…`, symlink check present). Pytest temp/cache confined to
`/tmp/ppaug036-pytest-tmp` (`-p no:cacheprovider`); product checkout untouched.

1. Product checkout verifier (unmodified, hydrated product assets):
   `python3 tools/verify_template_package.py` in `/home/cap/Code/Hypertext`
   → `PASS: 20 exact blank type-by-rarity templates; digests, dimensions,
   mapping, source, and provenance verified` (exit 0).
2. Candidate offline verifier in isolated hydrated checkout:
   `python tools/verify_template_package.py --root /tmp/ppaug036-cand27`
   → `PASS: 20 exact blank type-by-rarity templates; …` (exit 0).
   Pre-hydration baseline (from candidate evidence + confirmed LFS pointers
   here): FAIL with 22 errors (20 templates + 2 repair PNGs unhydrated).
3. Four targeted test files in isolated hydrated checkout:
   - `package/tests/test_template_release_inputs.py`: **20 passed**
   - `package/tests/test_template_package_persistence.py`: **7 passed**
     (includes `test_exact_persisted_template_package_passes`, previously
     failing on pointers — now PASSES)
   - `package/tests/test_babel_template_matrix.py`: **12 passed, 1 skipped**
     (skip needs cold provenance archive; pre-existing)
   - `package/tests/test_reference_pack_contract.py`: **7 passed, 2 failed**
   - Combined: **46 passed, 2 failed, 1 skipped** (exit 1).
   - Targeted positive pins also pass in isolation:
     `test_exact_persisted_template_package_passes` + 
     `test_real_metadata_pin_matches_persistence_and_all_twenty_records`: 2 passed.
   - Prior candidate baseline (unhydrated, per
     `docs/evidence/req-ppaug-036-release-inputs-2026-09-10.json:targeted_tests`):
     39 passed, 8 failed, 1 skipped. Hydration fixed 6 of 8; the 2 remaining
     fail for a different, out-of-scope reason (below).

## Remaining gaps (no release claim)

- The 2 remaining failures are NOT template-byte failures. Both
  (`test_daily_regression_template_is_not_appended_after_examples`,
  `test_generate_and_fix_positions_share_gemini_role_contract`) expect
  `["template", "example"]` but get `["template"]`. Root cause: the
  `013-moses` finished-card example
  (`templates/example_cards/013-moses/outputs/card_1024x1536.png`) in the
  `git archive` checkout is an unhydrated LFS pointer (actual bytes
  SHA256 `5d02276518c69d152495e83e0d777095cd93de44e211eb56aed6b839df7c2c89`
  vs expected `01abdb0b6efa54dc3ab3238533058f034f760f89432ed84a0642a37aafef36f7`
  → `image_sha256_mismatch` → ineligible). Recovery archive scope is only the
  20 templates + 2 repair PNGs; example-card objects were never recovered, so
  this gap is unchanged and out of scope for REQ-PPAUG-036 release inputs.
- Default-branch HEAD identity still unverified (omitted-branch reads return
  empty branch/no revision per prior evidence); no fresh remote HEAD observation
  claimed.
- Human full-resolution visual review gate still pending; object/hash success
  is NOT visual approval and does NOT authorize merge/release.
- No whole-suite green claimed; only the four targeted files + verifier above.
- Independent source-patch review of candidate `c3f7a88` still pending.
- All prohibitions honored: no `finish_git_review`, no submission, no
  publication, no rebuild, no deletions, no schedule changes.

## Reproduction

```bash
rm -rf /tmp/ppaug036-cand27 && mkdir -p /tmp/ppaug036-cand27
git --git-dir=/home/cap/.hermit/primes/cap/gitflow/repo-6.git archive c3f7a88db67edb36e1758506851a83bda2ae61c1 | tar -x -C /tmp/ppaug036-cand27
python3 - <<'PY'
# verify archive hashes (see task transcript) then hydrate 22 PNGs from
# /home/cap/evidence/submission-27-recovery/canonical-inputs.tar.gz into /tmp/ppaug036-cand27
PY
PYTHONPATH=/tmp/ppaug036-cand27/package /home/cap/Code/Hypertext/.venv/bin/python /tmp/ppaug036-cand27/tools/verify_template_package.py --root /tmp/ppaug036-cand27
cd /tmp/ppaug036-cand27 && PYTHONPATH=/tmp/ppaug036-cand27/package /home/cap/Code/Hypertext/.venv/bin/python -m pytest -q package/tests/test_template_release_inputs.py package/tests/test_template_package_persistence.py package/tests/test_babel_template_matrix.py package/tests/test_reference_pack_contract.py --basetemp=/tmp/ppaug036-pytest-tmp -p no:cacheprovider
```

Evidence report path: `/home/cap/evidence/req-ppaug-036-release-input-verification-2026-09-21.md`
Isolated checkout retained at: `/tmp/ppaug036-cand27` (uncommitted, outside all repos).
