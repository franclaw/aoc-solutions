# Day 12 continuation notes (session 2)

## New measured facts (this session)
- **No mundane room connects W↔E** (either direction) — all 36 rooms checked (conn0.py).
  W openings reach only N/S (or die). All eastward progress goes through elbows
  (W→N/S, N/S→E) and N↔S vertical corridors. The example rooms ARE fully connected
  (T has W→E=6) — so any real-input shortcut that assumes no-WE cannot run on the example.
- **H(1) holds on the real input, exactly**: across all 36 rooms' full T_1 tables,
  cross-side finite entries are ⊆ {(9,9)}, same-side off-diagonal finite = 0 (h1.py).
  Center-connection patterns per room at depth 1: 12 distinct, 3 rooms fully dead.
- Example exact full-model values: k=1 → 40, k=2 → 222 (matches brute), k=3 → 1168,
  k=4 → 6006 (val.py ex8; min attained at (mid,mid) for all k ≤ 4). k=5 run died
  (probably OOM/slow; table 3125²·16 per room).
- **Slot/center-lattice (slot.py) reduction is NOT exact**: on the example it gives
  d=2 = INF (wrong, true 222); on the real input H(3) fails with 290 violations.
  Reason: at depth ≥ 3 the live openings include centers of *deeper* sub-blocks,
  not just the depth-d children's centers. slot tables at d=1,2 ARE exact
  (live ⊆ slots at those levels), which is why the d=2 checks passed.
- Real input: k=3 answer NOT yet established (slot d=3 answer INF is not a valid bound
  since d=3 slot tables miss live non-slot openings).

## Proof skeleton (what IS sound)
Claim L(d) (live-set recursion): live openings of a depth-d tile (openings with any
finite pair to a different opening) = exactly those boundary positions that are live
positions of a boundary child (depth d−1), at the shared position. All paths between
boundary openings stay on live positions of visited children (non-live ⇒ trapped).
⇒ Exact pipeline = per (room, level): live position lists (local coords) + dense
live-to-live distance tables, composed by Dijkstra over the template grid with
wall-crossing edges (cost 1) matched by absolute coordinate.
Validated base: level 1 = full T_1 (BFS cross-checked on deployed maps, room v +
example rooms; val.py). Level 2 = live-pruned at level 1 = the slot d=2 tables
(match full-model real k=2 = INF = brute-verified).

## Open questions
- Growth of live counts per side per level (probe: livepipe.py). If it stays
  moderate (≤ few hundred through d=8), exact answer is computable.
- Example k=8 oracle (19472200): full model exact only up to k≈4/5. Plan: fit the
  min-path self-similarity from exact k≤4 (+5 if possible) values; the 40/222/1168/6006
  series does not fit a small linear recurrence extrapolating to 19472200; needs k=5+.

## Commands
- h1.py: H(1) verification (all rooms). conn0.py: mundane connectivity patterns.
- slotbuild.py input.txt 8: center-lattice build (aborts at H(3) — kept as diagnostic).
- val.py ex / real / ex8: full exact model on example / real / deeper example.
