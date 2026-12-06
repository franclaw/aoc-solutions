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

Total correct on first attempt: 10/10. Stars: 12.

## Operations notes
- Unlock in this event is LATE: Day 2 nominal 01:00 CET 2026-12-02 still 404 at 01:41; solved by systemd unit `aoc-day2-watch` polling to 200, waking via `openclaw system event --mode now`.
- `aoc status` on a not-yet-unlocked day prints `logged_in=False` even with a valid cookie (login marker absent on the 404 page). Verify auth against a live day before blaming the cookie.
- `~/.config/aoc/session` must hold the BARE cookie value (CLI prepends `session=`).
- Day 5 race: manual Day 5 p2 solve (from the async p2-fetch completion) and the aoc26-daily job both fired; manual submit landed CORRECT first, job's submit hit ALREADY_SOLVED. Harmless, but the daily job should skip when answer.txt shows a solved part.
- Day 6: the range job `aoc26-daily-at-unlock` fired at 06:00 Brussels (05:00Z = midnight New York), found the day unlocked on the first `status` call, and ran the whole loop with no manual help. Grid-reconstruction puzzles: never guess coordinates — derive the embedding from the adjacency relation and validate it (bijection + unit-step edges + edge count 2n(n-1)).

## Watcher incident log
- Day 4: NO job existed for Dec 4 — day03-at-unlock was a single-day cron (day=3 only), and the claimed "aoc-day4-watch" systemd watcher left no unit, no journal entry, no process: it was reported but never created. Day solved ~5h after unlock anyway, first-try both parts.
- Fix (Dec 4 11:25): job replaced by `aoc26-daily-at-unlock`, cron `0 0 5-25 12 *` America/New_York, solves today's date, idempotent skip when banked. Do not create single-day jobs again for this event.
