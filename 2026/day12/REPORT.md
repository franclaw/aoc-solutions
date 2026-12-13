# Day 12 — Unfathomable Workshop: solved model + result

STATUS: p1 candidate = **880280834374996** (root room `T`, 8 recursive expansions).
Everything below is implemented in this directory and reproducible; the old
`solve.py`/`SPEC.md` "open problem" framing is superseded (see §4).

## 1. The exact model (room-port graph)

Every opening in a fully deployed map is an opening of some mundane room, and
every cell-level path decomposes into intra-room walks between that room's own
openings plus unit steps through shared openings. Replacing each intra-room walk
by the room's own shortest opening-to-opening walk is exact, so

    answer = shortest path in the graph
        nodes: (room, side) for every room of the (m^(L-1) x m^(L-1)) room grid
        edges: (room,s)->(room,s')  cost D0[type][s][s']   (BFS inside the room)
               (room,s)->(neighbour,opp s) cost 1          (through the opening)

with sources = W ports of room-column 0, targets = E ports of the last room
column. Here m = 19 and a map of level L (side m^L cells, i.e. puzzle
"k expansions" = level k+2) has m^(L-1) rooms per side.

Implemented twice, independently: `exact.py` (Python) and `rg.c` (Dial bucket
queue, handles L=4 = 1.9e8 nodes in ~40 s).

## 2. Scalable form: hierarchical live-port tables (exact, tiny)

A level-d tile has m^(d-1) openings per side, all at rows/cols `9 + 19*t`
regardless of room type, so every inter-tile crossing is between aligned
openings and costs 1. Call a boundary port of a tile LIVE if it can reach
another boundary port of that same tile. Dead ports are unusable by any path:
any path that enters a child tile at a port must leave it at a different port.
So per (type, level) it suffices to keep the live ports, their connected
components and their exact mutual distances; composition = Dijkstra over the
19x19 grid of children using the children's tables (cost 1 across walls,
index-preserving). Implemented in `hier.py` (connectivity) and `hier_d.py`
(distances). Port index convention: parent index = band*K + child index
(validated against a direct union-find over the whole room grid, level 2, both
inputs: `hier.check_level2`).

Measured on the real input: the live-port structure reaches an exact fixed
point after one level — every type keeps precisely its own level-1 side pattern,
with only the central port (index (m^d-1)/2) of each live side, and components
of at most 4 ports. So the model runs to level 10 instantly.

## 3. Validation

* example (m=5): brute-force BFS on fully materialised maps (independent of the
  model): L=2 -> 40, L=3 -> 222 (both also stated in the puzzle text), L=4 ->
  1168, L=5 -> 6006 (3125^2 map), L=6 -> 30520 (15625^2 map). The model
  reproduces all of them, and gives **19472200** at L=10 = the puzzle-stated
  value for the example with 8 expansions. `gt56.log`.
* real input (m=19): L=2 cell BFS = no W-E path, but N-S = 836 — model says the
  same. L=4 (room grid 6859x6859) with `rg.c`: W-E = NO_PATH, N-S = 758374 —
  model says exactly 758374. So the model is confirmed on the real input in a
  direction where it makes a non-trivial positive prediction, including the
  distance.
* real input, root `T`: model L=2 -> 1236, L=3 -> 38136 = independent Python
  room-graph Dijkstra results; L=4 -> 1150908 vs `rg.c` (see `realT4.log`).

## 4. Which room is the root?

The puzzle text says: "In both this example and your actual input, the entire
workshop consists of a single instance of room T (room names are case-sensitive)".
In the example `T` is also the first block. Taken as "first block", the real
input's root is `v`, whose type has no east-side channel at ANY level (proved
by the fixed point; the exact solver independently confirms the whole level-4
map is not W-E connected) -> no answer would exist. The real input does contain
a room literally named `T` (a west-east wire type), and the case-sensitivity
warning is meaningful precisely because a lowercase `t` also exists there. So the
workshop root is the room named `T`, which is what makes part 1 well-posed.
Levels 2..10 for root `T`: 1236, 38136, 1150908, 34833030, 1053410270,
31849581184, 962961271228, 29114898620228, **880280834374996**.

Caveat: if the intended root were instead one of the other west-east-capable
types (`c`, `n`, `W`, `G`, `H`, `q`, `h`, `j`, `t`, `b`, `9`), the number would
differ (they are all distinct); `v` and the other 23 types give no path at all.

## 5. Reproduce

    python3 core.py example_1.txt 2 3 4 5 6          # brute-force ground truth
    python3 hier_d.py example_1.txt 10               # -> 19472200 at level 10
    python3 hier_d.py input.txt 10                    # fixed point, root v: NO_PATH
    python3 p1.py                                     # -> p1 for root T
    python3 dumpcase.py input.txt 4 /tmp/c.bin && ./rg /tmp/c.bin   # exact L=4
