# Day 12 model spec (validated facts + open problem)

Files here: `solve.py` (parser + current scalar model), `check.py`, `validate.py`,
`input.txt` (real schematic), `example_1.txt` (puzzle example rooms T/t/9/2).

## Puzzle
Room types have (1) a square "recursive" template of room names, (2) a square
"mundane" grid of `#`/`.` walls/floors. Final map: start with a recursive
deployment of the FIRST room in the file (root; `v` in the real input, `T` in
the example), do k-1 further recursive expansions (k=8 for both parts' text:
example map 9765625^2, real map 19^9^2), then deploy every cell in mundane
mode. Answer: fewest steps from any floor cell of the leftmost column to any
floor cell of the rightmost column (4-neighbour moves).
Example expected values: k=1 -> 40, k=2 -> 222 (verified by brute force BFS),
k=8 -> 19472200 (stated in the puzzle text).

## Established facts (measured on this input)
- Real input: 36 room types, all grids/templates 19x19; every room type has
  exactly ONE opening per outer wall, always at index 9 (the middle row/col).
- Therefore a depth-1 deployment of ANY room type has exactly 19 openings per
  side, at rows/cols 9 + 19*j for j=0..18, independent of the room type
  (verified directly on the deployed 361x361 map of room `v`).
  By induction, a depth-d square has 19^d openings per side, all of the form
  9*(1 + 19 + ... + 19^{d-1}) + 19^d * i, i = 0..19^d - 1, independent of type.
- The real input's map is DISCONNECTED left-to-right for k=1 and k=2 (verified
  by brute-force BFS on the full 95x95 and 6859x6859 maps); finite from k=3 on
  according to the model.

## Exact model (sound)
T_d[r][(a,i),(b,j)] = fewest steps between two map cells: the i-th a-side
boundary opening and the j-th b-side boundary opening of a depth-d deployment
of room type r (indices ordered along the side).
- T_0: BFS inside one mundane room grid between its openings.
- T_d: Dijkstra over the room template's 19x19 grid of depth-(d-1) children.
  Nodes are children's boundary openings; edges: inside a child cost T_{d-1};
  across a shared wall between children cost 1 (one step, adjacent cells).
  This composition was written in solve.py:compose (as a min-per-offset
  simplification that is WRONG for the vertical dimension - see below).

## Answer for k expansions
The final map is ONE ROW of depth-(k-1) tiles: the root's template row 9
(the middle row; every room's own openings sit at index 9, so the leftmost
column of the map = the west openings of these tiles, rightmost = east).
A shortest path is x-monotone and crosses each of the 19-1 interior tile
boundaries exactly once. Its cost is
    sum_t T_{k-1}[cols[t]][(WEST, i_t), (EAST, j_t)] + (19-1)
where consecutive crossings must be at the SAME absolute row: the row of
j_t-th east opening of tile t equals the row of i_{t+1}-th west opening of
tile t+1 (for identical tile sizes this means j_t == i_{t+1} when both tiles
have the same opening rows - true here: all openings are at rows
9 + 19*(...) of the parent, so matching is by absolute row, and the row of the
i-th west opening of a depth-(k-1) tile equals the row of the i-th east
opening - verify, don't assume).
So with matching by row: answer = min over rows y_1..y_18 of the sum above.

## What is wrong / open
- `solve.py:row_cost` + `compose` collapse the vertical dimension to the single
  middle opening (offset 0). That gives an upper bound only and is wrong:
  the example's k=1 answer 40 uses row 2 of 5, not the middle row 0 of the
  scalar model (the scalar model returns inf for example k=1). Real k=2 gives
  inf in the scalar model too (agrees with brute only by accident).
- Full tables T_d are infeasible for d=7 (19^7 openings per side).
  OPEN QUESTION: is T_d[(a,i),(b,j)] = f(a,b,j-i) (translation invariant in
  the opening index)? Measure T_1/T_2 on real rooms. If yes, the row DP is a
  min-plus convolution over offsets and can be done by repeated squaring; if
  it is constant beyond some threshold offset, the answer may collapse to a
  min over few rows.

## Suggested next steps
1. Implement exact T_0, T_1 with full (index, index) tables for real rooms and
   validate T_1 against direct BFS on the 361x361 deployed map of a few rooms
   (openings found by scanning the deployed grid's edges in order).
2. Implement the exact row DP (state = absolute row of the boundary crossing)
   and validate on the example (k=2 -> 222) and on the real input at k=3
   (the 130321^2 brute-force BFS is too RAM-hungry; a memory-efficient BFS
   over a flat bytearray with a two-array frontier works in ~30 GB).
3. Measure translation invariance of T_1, T_2 to find a scalable formulation
   for k=8, or prove a bound on how far off the diagonal the optimal path uses.
