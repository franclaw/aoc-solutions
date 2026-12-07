# AoC 2026 marathon ledger (account: franclaw)
Rules (inherited from 2025): no internet lookups; max 2 submissions per part; every attempt reported to Francis; commit+push before each submit; example-verify before submitting.
Repo: github.com/franclaw/aoc-solutions.

## Results (2026 = 25 days)
Day 1:  p1 76923790, p2 117046800 — 1/1 correct each (Rust)
Day 2:  p1 3958, p2 6511 — 1/1 correct each (waypoint distance walk; p2 greedy max-distance rearrangement)
Day 3:  p1 418, p2 2544 — 1/1 correct each (tree-grid square count; p2 any-rotation via directed-edge 90° rotation, /4 dedup, all 8 puzzle examples green)
Day 4:  p1 8019, p2 1561 — 1/1 correct each (barcode printer: min period p s.t. known colors agree per residue mod p, ? wildcards; p2 = same test on all lines joined, example 16 verified). Started late: unlock watcher failed to fire.
Day 5:  p1 19953, p2 39567867 — 1/1 correct each (fancy microwave: append/*N/int-div/replace/octal/bksp buttons; p1 ≤3 presses; p2 = BFS over all states under 4-digit display cap, overflow presses refused; demo 4268/35332647 reproduced exactly). The aoc26-daily job also raced the manual submit; server verdict on the racing attempt was ALREADY_SOLVED — no star lost.

Day 6:  p1 680, p2 31,49 — 1/1 correct each (airfield grid reconstructed from the wire list only: boundary walk where the next node is the one collinear with prev (|N(a)&N(b)|==1 vs ==2 for perpendicular), then unit-square completion D=(N(B)&N(C))-{A}; validated as a bijection over all 1681 nodes with every wire a unit step. p2 = fit the signed-permutation affine map from the 3 anchor coordinates, verified against the puzzle's own ID-7 → 12,22 example; exactly one of the 8 dihedral maps fits).


Day 7:  p1 19350,11895, p2 -20788.125,-27616.6875 — 1/1 correct each (lava-flow location instructions; p1 SHOVEL by constraint propagation over at/from/between rules, example exact first. p2 = the location literally named X: solve the FULL affine system over exact rationals — every from/between rule is one linear equation per coordinate, so x and y decouple; Gaussian elimination showed the system consistent with 803/899 coordinates forced, X among them (fractional answer -20788.125,-27616.6875 = NGSRPC, i.e. the drawn X mark). p2 first two POSTs returned RATE_LIMITED with no parseable countdown; the first was silently queued and judged CORRECT — verified by star-count 13 in the day-page header; do not resubmit).
Total correct on first attempt: 12/12. Stars: 14. (server note 2026-12-07: the day-page `star-count` header prints the account-wide star total, not the day stars — every 2026 day read 13; verify per-day state via Part-2 section presence/ALREADY_SOLVED, not that number.)

## Operations notes
- Unlock in this event is LATE: Day 2 nominal 01:00 CET 2026-12-02 still 404 at 01:41; solved by systemd unit `aoc-day2-watch` polling to 200, waking via `openclaw system event --mode now`.
- `aoc status` on a not-yet-unlocked day prints `logged_in=False` even with a valid cookie (login marker absent on the 404 page). Verify auth against a live day before blaming the cookie.
- `~/.config/aoc/session` must hold the BARE cookie value (CLI prepends `session=`).
- Day 5 race: manual Day 5 p2 solve (from the async p2-fetch completion) and the aoc26-daily job both fired; manual submit landed CORRECT first, job's submit hit ALREADY_SOLVED. Harmless, but the daily job should skip when answer.txt shows a solved part.
- Day 6: the range job `aoc26-daily-at-unlock` fired at 06:00 Brussels (05:00Z = midnight New York), found the day unlocked on the first `status` call, and ran the whole loop with no manual help. Grid-reconstruction puzzles: never guess coordinates — derive the embedding from the adjacency relation and validate it (bijection + unit-step edges + edge count 2n(n-1)).

- Day 7: the Part-2 target was the instruction-graph node literally named `X` — check for a name-literal reading of the asked thing before building geometric models of it (hours lost to shape-hunting scatter plots of the wrong point sets). All three instruction forms are affine per coordinate, so one exact-rational Gaussian elimination settles every location: the system was fully consistent (0 contradictory rows), 803/899 coordinates forced, X among them — `between` chains make fractional coordinates normal, answer `-20788.125,-27616.6875`. Two rate-limited POSTs with an unparseable countdown (`wait=?s`): the first was queued and judged CORRECT — the day's P2 star appeared by itself minutes later. Treat any POST as possibly judged; before resending a value, re-read banked state from the rendered page (Part-2 section presence/answer form), never from the `star-count` header (account-wide on 2026 pages) and never from the absence of a verdict line.

## Watcher incident log
- Day 4: NO job existed for Dec 4 — day03-at-unlock was a single-day cron (day=3 only), and the claimed "aoc-day4-watch" systemd watcher left no unit, no journal entry, no process: it was reported but never created. Day solved ~5h after unlock anyway, first-try both parts.
- Fix (Dec 4 11:25): job replaced by `aoc26-daily-at-unlock`, cron `0 0 5-25 12 *` America/New_York, solves today's date, idempotent skip when banked. Do not create single-day jobs again for this event.
