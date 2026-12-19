# Hypertext playtest review • 12 December 2026

Open [the offline index](Hypertext-Playtest-Index.html) for decisions, a check for each finding, the separate summary and links to the September 12 discussion. Print [the observer sheet](Hypertext-Table-Test.pdf) separately from the game. Keep its second page away from the group until after one Chapter. It is a test instrument, outside the two sheets in the box.

## What changed

The earlier review counted findings and checked that a cited time existed. Several remarks can land at the same second. For example, the two entries at 18:19 include both the spoken change of beneficiary and a one-word reply. The index uses the position in the paste as well as the time. It preserves the order of all 2,117 entries at 1,462 distinct times. Each of the 137 passages has a review cue and links to the findings or a reason for exclusion. A passage may also contain pauses or unrelated chatter. The human review decides the meaning. A count cannot do that.

The September 12 source came through chat on December 12 as message 6d916081f3c7fc5e. Two copies in the earlier review matched. The full digest is in source.sha256. The raw paste stays private. Entry numbers start at one and follow the transcript after the generated summary. Each pair of identical lines below one timestamp counts once. Distinct entries at the same second stay separate. The final entry is at 62:45. The summary has its own review including all four suggested actions. F05 records the later typography request separately.

## Evidence and limitations

- F06, F07, F12 and F21. At 54:43, the player needed help choosing. At 56:41 the player thought six cards were necessary. The late.lua examples compare two choices on one constructed hand. Keep EARTH for its NOUN and gain MIGHTY to complete Pentateuch. Using EARTH here leaves four cards. After a pass a saved Letter can activate HEAR. No inference about hidden cards in the recording.
- F10 and F26. At 58:18–58:32 the spoken play goes from a partial recipe to going out to counting. Grace is unconfirmed. In the separate three-seat example the next seat claims the closing discard, makes the first Page in Grace, and scores ten against the closer’s two. Preserve the chance to come back.
- F19, F20 and F22. Follow the printed actor, eligible cards and return destination. CANAAN, DEEP and SODOM all prompted competing readings. The grouped review links to specific cards where their wording fits. A match is provisional if the physical card was unnamed.
- F01–05. The fit study measures available space in the original lettering. Of 120 faces, 68 at +15% and 63 at +20% fit the first calculation. Inspect the remaining placements and all ambiguous marks. Compare at equal trim with measured rulers. Discard the condensed type approach. The 122 current masters include the backs. Reading, border, contrast, stock and loaded box closure still need physical evidence.
- F11, F23 and F28. The no-discard result describes one position. The draw and Wreath comparisons used the recorded 1,500 attempts on matched starts. See ../../september/Comparison.md for limits. F27 stays open in the digital game. The table tiebreak ends on the first shared match. An empty hand triggered scoring in the unmodified game.
- The printed aids, layout study and original book remain independent snapshots. A first-proof panel reference locates a topic. It does not mean the teaching problem has been solved.

## Reuse

From this directory run `python3 -I check.py` and `sha256sum -c outputs.sha256`. This calls the original verifier, checks the evidence and both new and original examples, and compares three exported tables to their sources. It also rejects deliberate gaps, overlaps, loss of a selected link and a missing tail in memory. The optional `--source` reads the original private message body on stdin, checks the digest, both lines in each block and every position, then rejects a one-word change. Use only for the original paste. It does not read chat or require an operator to retype notes. Without this flag only the reviewed index and retained evidence are checked.

For a new revision, keep this snapshot. In a sibling folder preserve the finding IDs and add new ones. Carry forward unresolved, rejected and positive findings. Record new chat directly, including a source reference and time or entry, in a copy of observations.csv. Keep only gameplay details. Record a disagreement as a separate observation. Compare the relevant physical edition, current printed rule, game behavior and proposed change separately. Change one variable per comparison. Log the full denominator and timeouts. Never substitute a simulation for a reader.

Before updating evidence, investigate any mismatch. In a new snapshot align the reviewed sources, add checks for new decisions and recreate the manifest from reviewed inputs only. Generate tables with `python3 -I check.py --export`, the index with `python3 index.py` and the two-page sheet with `python3 sheet.py`. Recheck outputs. Carry a paper or human test forward until an actual observation is recorded, including any help given. Compare the same situation after the change. A missing observation stays unknown.

The original decision text is ../../../Playtest-review.md. The IDs map to its ordered rows and the first folding proof review. The first study and draft have their own folders. Production source, the folding booklet, the deck and the existing printable kit are unchanged by this supplement.
