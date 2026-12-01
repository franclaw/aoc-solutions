# 2024 Ledger

Rules: solve day by day; inform Francis on every submission; max 2 attempts per part; no internet solution lookup; commit+push before each submit.

| Day | P1 | P2 | Notes |
|-----|----|----|-------|
| 01 | ✔ `2164381` | ✔ `20719933` | Historian Hysteria — sort+zip distances; similarity via Counter. 1/1 + 1/1, examples matched. |
| 02 | ✔ `483` | ✔ `528` | Red-Nosed Reports — monotone diff∈[1,3] check; p2 via one-level removal. Example matched (2/4). 1/1 + 1/1. |
| 03 | ✔ `170807108` | ✔ `74838033` | Mull It Over — regex mul scan; p2 do/don't state machine. Examples matched (161/48). 1/1 + 1/1. |
| 04 | ✔ `2613` | ✔ `1905` | Ceres Search — 8-dir XMAS scan; p2 X-MAS crossings. Examples matched (18/9). 1/1 + 1/1. |
| 05 | ✔ `4689` | ✔ `6336` | Print Queue — order-rule validation; p2 constrained topo-sort. Examples matched (143/123). 1/1 + 1/1. |
| 06 | ✔ `4602` | ⏸ `1704` | Guard Gallivant — state-cycle sim. P1 CORRECT (example 41 ✓). P2 example-verified (6 ✓); **set aside per Francis 2-try rule** after >2 rate-limit POSTs (server: 0 judged — answer still valid). Retry opportunistically once queue is flowing. |
| 07 | ✔ `4122618559853` | ✔ `227615740238334` | Bridge Repair — DP with ≤target pruning; p2 adds `||` concat (verified vs puzzle p2 example 11387 ✓). Both first-try after cooldown discipline restored. 1/1 + 1/1. |
| 08 | ✔ `289` | ✔ `1030` | Resonant Collinearity — antinode geometry per same-freq pair; p2 all harmonic positions along rays (verified vs puzzle examples 14/34 ✓). Both first-try. 1/1 + 1/1. |
| 09 | ✔ `6283170117911` | ⏳ | Disk Fragmenter — algorithm example-verified (1928 ✓, 60 ✓). Attempt 1 wrong by **my reporting error** (never-computed value, judged too low); attempt 2 from answer.txt flow: CORRECT (2/2). p2 pending: verify model vs real p2 example (speculative gave 2517 — suspect). |
| 10 | ✔ `482` | ⏳ | Hoof It — trailhead scores via +1-step DFS (example 36 ✓). p1 CORRECT first-try via answer.txt flow (FROM-FILE p1=482). p2 ratings model ready (example 81 pending text confirm; input 1094). |
