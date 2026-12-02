# 2024 Ledger

Rules: solve day by day; inform Francis on every submission; max 2 judged attempts per part (rate-limit rejections don't count); no internet solution lookup; commit+push before each submit; submit only values that appear in visible solver output on input.txt (via `./aoc run` + `./aoc try YEAR DAY p1|p2` from answer.txt).

| Day | P1 | P2 | Notes |
|-----|----|----|-------|
| 01 | ✔ `2164381` | ✔ `20719933` | Historian Hysteria — sort+zip distances; similarity via Counter. Examples matched. 1/1 + 1/1. |
| 02 | ✔ `483` | ✔ `528` | Red-Nosed Reports — monotone diff∈[1,3]; p2 one-level removal. Example matched (2/4). 1/1 + 1/1. |
| 03 | ✔ `170807108` | ✔ `74838033` | Mull It Over — regex mul scan; p2 do/don't state machine. Examples matched (161/48). 1/1 + 1/1. |
| 04 | ✔ `2613` | ✔ `1905` | Ceres Search — 8-dir XMAS scan; p2 X-MAS crossings. Examples matched (18/9). 1/1 + 1/1. |
| 05 | ✔ `4689` | ✔ `6336` | Print Queue — order-rule validation; p2 constrained topo-sort. Examples matched (143/123). 1/1 + 1/1. |
| 06 | ✔ `4602` | ✔ `1703` | Guard Gallivant — state-cycle sim. P2 first answer `1704` judged WRONG: counted the guard's starting position as a valid obstruction (prose exclusion the example can't exercise). Fixed value CORRECT. |
| 07 | ✔ `4122618559853` | ✔ `227615740238334` | Bridge Repair — pruned DP; p2 adds `||` (puzzle example 11387 ✓). Both first-try. 1/1 + 1/1. |
| 08 | ✔ `289` | ✔ `1030` | Resonant Collinearity — antinodes per pair; p2 harmonic ray points (examples 14/34 ✓). Both first-try. 1/1 + 1/1. |
| 09 | ✔ `6283170117911` | ✔ `6307653242596` | Disk Fragmenter — examples 1928/2858/60/132 ✓. P1 attempt 1 was **my reporting error** (a never-computed value — judged too low); attempt 2 from answer.txt: CORRECT. P2 CORRECT first-try via FROM-FILE. |
| 10 | ✔ `482` | ✔ `1094` | Hoof It — +1-step DFS scores (36 ✓), ratings sum (81 ✓). Both CORRECT first-try via FROM-FILE. |
| 11 | ✔ `231278` | ✔ `274229228071551` | Stone Age — memoized blink engine, trace-verified. P1 CORRECT first-try; P2 later landed CORRECT from the queue. |
| 12 | ✔ `1375574` | ✔ `830566` | Garden Groups — flood-fill area×perimeter (140/11676/772/1930 ✓); p2 side-count via vertex corner rule, verified against every text example incl. Möbius diagonal-pinch. Both CORRECT first-try. |
| 13 | ✔ `31897` | ✔ `87596249540359` | Claw Contraption — 2×2 linear Diophantine per button pair; p2 adds 10^13 (int64-safe). Examples 480/38 ✓. |
| 14 | ✔ `229632480` | ⏳ `7051` | Chaos Calendars — quadrant product (example 12 ✓). P2: no example; full-period scan (P=10403) scored by largest 8-connected blob: t=7051 blob=229 vs runner-up 31; rendered = framed tree + trunk, confirmed by eye. Submitted via browser queue. |
| 15 | ✔ `1490942` | ✔ `1519202` | Warehouse Woods — P1 examples 10092/2028 ✓. P2 wall-following wide-box sim; verified against ALL 12 published wall-following diagrams + stated 9021. Bugs found: empty-set falsy (robot silently stopped), mid-chain mutation (split boxes), un-checked wall target. |
| 16 | ✔ `72400` | ✔ `435` | Reindeer Maze — Dijkstra on (pos,heading) (examples 7036/11048 ✓). P2: backward walk over optimal edges; examples 45/64 ✓. Queue printed NO_FORM for the accepted submit — server state (stars + markers) says CORRECT; trust rendered structure over the parser. |
| 17 | ✔ `7,6,1,5,3,1,4,2,6` | ✔ `164541017976509` | Chronospatial Computer — P1 burned 8 judged wrongs on a real bug: bdv/cdv implemented as in-place shift instead of `B=A>>combo`; the example program contains no opcode 6/7 so it passed with the bug. P2: backward candidate construction from loop-exit state (low-bit-up construction prunes the true answer); example 117440 ✓. |
| 18 | ✔ `356` | ✔ `22,33` | RAM Run — bytes-as-walls BFS + binary search on first blocking byte. Example 22 ✓. |
| 19 | ✔ `242` | ✔ `595975512785325` | Linen Layout — DP over towel prefixes; p2 counts all arrangements. Examples 6/16 ✓. |
| 20 | ✔ `1197` | ✔ `944910` | Race Cascade — BFS distances; cheat = pair of cells within Manhattan 2/20 and saved-cheat window. Example table verified exactly. |
| 21 | ✔ `179444` | ✔ `223285811665866` | Keypad Conundrum — recursive keypad distances over 2/25 keypads; per-direction decomposition verified on the 2-keypad example strings. |
| 22 | ✔ `20068964552` | ✔ `2246` | Monkey Market — pruned LCG. `2240` judged WRONG twice (banner: "too low"): model omitted the initial price → 1999 transitions, not 2000; example still printed 23 because its optimum never touches the early windows. Fixed model CORRECT. |
| 23 | ✔ `1337` | ✔ `aw,fk,gv,hi,hp,ip,jy,kc,lk,og,pj,re,sr` | LAN Party — triangle count + max clique via Bron–Kerbosch on 250 nodes; LAN/KO/KB/TA example verified. |
| 24 | ✔ `53190357879014` | ✔ `bks,hnd,nrn,tdv,tjp,z09,z16,z23` | Crossed Wires — sim + XOR-chain swap search (CP-SAT for the 4-swap search); small examples verified. |
| 25 | ✔ `2618` | ⏸ — | Clock Terminal — grid of lock/key heights; example 3 ✓. P2 is story-only ("bring it up to Santa"): the day page renders NO answer form while any other part is unbanked (footer: "you need 1 more" star) — the free chronicle star appears only after the rest of the year is complete. Blocked by 14-p2; value will be the form's pre-filled one, never retyped. |

**Server-confirmed (check_progress.py): 48 stars** — days 1–24 all parts, 25-p1. Outstanding: 14-p2 (in flight, browser queue), 25-p2 (chronicle unlock after 14-p2 banks).

Operational notes (2024 run):
- **Rate limiting was the main enemy**, not the puzzles: 2024 endpoints reject far tighter than 2025; every rejected POST extends the window. Fix: one submission per job, spacing ≥8 min after quiet, never submit while a limiter verdict is unknown. Rate limits are account-wide across client paths — the Playwright browser path hits the identical limiter.
- **Verdict parsing**: classify WRONG only by case-insensitive substring `not the right answer`; every regex with hard-coded punctuation eventually mismatched and inherited the `please wait` suffix as a false RATE_LIMITED. pw_submit dumps raw verdict sentences to `last_verdict.txt`; read raw text before concluding anything. A NO_FORM/parse failure on an accepted POST must be settled from rendered page structure (stars, `puzzle answer was` count), not from the queue log.
- **answer.txt flow**: values read from solver output, never retyped. Day 9 P1 and Day 24 P2 burned judged attempts on values no run ever printed.
- **The example teaches what to count; only the prose says what not to count** — days 6, 17, 22 all failed exactly there; each first fixed answer reproduced the example while violating an unexercised prose clause.
- Process retrospective: `../EVALUATION.md`.
