# 2024 Ledger

Rules: solve day by day; inform Francis on every submission; max 2 judged attempts per part (rate-limit rejections don't count); no internet solution lookup; commit+push before each submit; submit only values that appear in visible solver output on input.txt (via `./aoc run` + `./aoc try YEAR DAY p1|p2` from answer.txt).

| Day | P1 | P2 | Notes |
|-----|----|----|-------|
| 01 | ✔ `2164381` | ✔ `20719933` | Historian Hysteria — sort+zip distances; similarity via Counter. Examples matched. 1/1 + 1/1. |
| 02 | ✔ `483` | ✔ `528` | Red-Nosed Reports — monotone diff∈[1,3]; p2 one-level removal. Example matched (2/4). 1/1 + 1/1. |
| 03 | ✔ `170807108` | ✔ `74838033` | Mull It Over — regex mul scan; p2 do/don't state machine. Examples matched (161/48). 1/1 + 1/1. |
| 04 | ✔ `2613` | ✔ `1905` | Ceres Search — 8-dir XMAS scan; p2 X-MAS crossings. Examples matched (18/9). 1/1 + 1/1. |
| 05 | ✔ `4689` | ✔ `6336` | Print Queue — order-rule validation; p2 constrained topo-sort. Examples matched (143/123). 1/1 + 1/1. |
| 06 | ✔ `4602` | ⏸ `1704` | Guard Gallivant — state-cycle sim. P1 CORRECT (example 41 ✓). P2 example-verified (6 ✓), never judged (rate-limit only); set aside per 2-try rule, still queued for a clean window. |
| 07 | ✔ `4122618559853` | ✔ `227615740238334` | Bridge Repair — pruned DP; p2 adds `||` (puzzle example 11387 ✓). Both first-try. 1/1 + 1/1. |
| 08 | ✔ `289` | ✔ `1030` | Resonant Collinearity — antinodes per pair; p2 harmonic ray points (examples 14/34 ✓). Both first-try. 1/1 + 1/1. |
| 09 | ✔ `6283170117911` | ✔ `6307653242596` | Disk Fragmenter — examples 1928/2858/60/132 ✓. P1 attempt 1 was **my reporting error** (a never-computed value — judged too low); attempt 2 from answer.txt: CORRECT. P2 CORRECT first-try via FROM-FILE. |
| 10 | ✔ `482` | ✔ `1094` | Hoof It — +1-step DFS scores (36 ✓), ratings sum (81 ✓). Both CORRECT first-try via FROM-FILE. |
| 11 | ✔ `231278` | ⏳ `274229228071551` | Stone Age — memoized blink engine, trace-verified (1/6-blink states, 22, 55312 ✓); p2 text confirmed 75 blinks. P1 CORRECT first-try. P2 verified but swallowed by rate limiter twice — never judged, 0 attempts used; queued. |
| 12 | ✔ `1375574` | ✔ `830566` | Garden Groups — flood-fill area×perimeter (140/11676/772/1930 ✓); p2 side-count via vertex corner rule, verified against every text example: 80/436/236/368/1206 ✓ incl. Möbius diagonal-pinch. Both CORRECT first-try. |

**Server-confirmed: 22 stars** (days 1–5 full, 6p1, 7 full, 8 full, 9 full, 10 full, 11p1, 12 full).
**Queued, verified, never judged:** 11-p2, 6-p2 → then day 13+.

Operational notes (2024 run):
- **Rate limiting was the main enemy**, not the puzzles: 2024 endpoints reject far tighter than 2025; every rejected POST extends the window. Fix: one submission per job, 90 s+ spacing, never submit while a limiter verdict is unknown.
- **answer.txt flow** (`./aoc run` → `./aoc try YEAR DAY p1|p2`): values are read from solver output, never retyped. This structurally prevents the Day 9 P1 failure mode (submitting a value that was never computed).
- **Verdict parsing**: `isnotvalid`/`ifyouwait`/`DANGER`/`doyouhavetoomuchcoffee` are the only structural states; never trust prose or the answer-history table on a rejected page.
- Process retrospective: `../EVALUATION.md`.
