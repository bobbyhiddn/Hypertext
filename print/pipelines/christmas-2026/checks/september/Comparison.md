# What happened on the same deals

**Keep the current pass for Christmas.** When a short hand needs to grow, taking only one Word leaves that hand stuck. The Record Wreath experiment gave little reason to change the two-point award. Neither trial has been added to the family rules.

## Quick games with two to six seats

Each row starts with 250 games. The first strategy uses the game's preference for building a short hand toward a Lot. The second picks randomly among the moves offered by the game. Both are computer tests. Neither estimates the family's playing time.

| Strategy | Rule | Finished | Hit limit | Mean turns per finished game | Mean Pages per finished game |
| --- | --- | ---: | ---: | ---: | ---: |
| Build toward a Lot | Christmas | 246 | 4 | 28.34 | 4.85 |
| Build toward a Lot | Keep only one | 81 | 169 | 25.05 | 3.68 |
| Build toward a Lot | Spend Record Wreath | 245 | 5 | 27.20 | 4.93 |
| Random | Christmas | 245 | 5 | 25.64 | 2.16 |
| Random | Keep only one | 245 | 5 | 24.55 | 2.06 |
| Random | Spend Record Wreath | 244 | 6 | 25.49 | 2.09 |

**The short average for the one-card rule leaves out 169 unfinished games** under the first strategy. Include every opening Chapter, counting time up to the limit, and the mean jumps from 9.45 to 40.54 turns. With random choices it falls from 9.30 to 8.63. This is sensitive to how often players activate the revealed card.

### Keep the revealed Word alone

Start with two cards and keep passing. After four End discards, the current rule leaves six cards and the trial leaves two. With one draw followed by one discard, a player who needs five cards has no way to build that set by passing alone. A different move or another player's effect could still help. In 159 of 250 games under the first strategy, a player passed from two and ended with two on at least three successive turns. That happened in zero of the corresponding Christmas games. The repeated pattern did not appear three times in a row under random play.

### Trade the first Page's Wreath

The trial allows a player to give up the Record Wreath's 2 points to cover the single Letter for a hand activation on a later turn. It keeps the printed and ability costs. The Wreath cannot be earned again that Chapter. It never pays another effect, never becomes a saved Letter and cannot be spent in Grace. The Empty Wreath stays worth 2.

The experiment exercised the option at the first legal opportunity with the first affordable Word. This deliberately tests eager spending. Across all attempts it happened 361 times with the first strategy and 198 with the second. On the 241 matched deals where the current and Wreath games both finished under the first strategy, means went from 28.01 to 27.06 turns and 4.81 to 4.95 Pages. The median change was zero for each measure. Completion changed by one game in each group. A human might choose differently.

## How the comparison worked

* Each strategy used seeds 1 through 50 at each seat count from 2 through 6, three Chapters per game. The harness matched the original Tower order, Sheol, hands and Lots. Later shuffles can diverge. Each change ran alone, in its own process. The Christmas rules kept both draws and both point awards.
* We stopped an individual Chapter after 25 times the number of starting seats in ordinary turns. This is a test limit. Reaching it does not prove that a game would run forever. Turns include tiebreak turns and exclude Grace. Pages count all shared matches recorded during scoring Chapters, including Grace, even if a Page was later spent. A tiebreak match earns no points.
* Each move checked that all 90 Words were accounted for exactly once. Focused tests cover both draw sizes, real activation costs, a refused second Wreath spend, no second award, Grace, Empty Wreath and reset. The game exports matched the kit.

## A separate tiebreak finding

In the unmodified digital game, an empty hand can trigger a new round of scoring during a tiebreak. In a controlled 11–11 tie, the game awarded 13–3 without a Page. The [original trace](tie-raw.txt) shows the extra score. The printed rule already ends on the first shared match with no scoring. For the table comparison, the same isolated adjustment in all three cases lets play continue at zero cards until a shared match. The [table trace](tie-table.txt) keeps both scores at 11 and awards the win to the player who makes the Page. The game repository remains unchanged.

The unmodified tiebreak code attempted to score again in 6, 5 and 6 random games respectively, and in zero games using the first strategy. Those cases were tagged separately in the raw comparison. The table numbers above use the printed finish. All other results matched on replay.

[Summary and paired results](summary.txt) · [Breakdown by seat count](by-seat.txt) · [Table results](trials-table-50.csv) · [Unmodified tiebreak comparison](trials-raw-50.csv)

To repeat with Lua 5.1, run from the Hypertext-Game checkout at c23a33e. All generated files stay under this delivery.

```sh
T=/home/cap/deliveries/hypertext/christmas-2026/checks/september
python3 "$T/run_trials.py" 50 table
python3 "$T/run_trials.py" 50 raw
python3 "$T/summarize.py"
lua5.1 "$T/teach.lua"
lua5.1 "$T/tie.lua" raw
lua5.1 "$T/tie.lua" table
```

