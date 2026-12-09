#!/usr/bin/env python3
"""Advent of Code 2026 Day 9 - Peaceful Parlor.

Deduce as many damaged trace tiles ('.') as possible by enforcing that every
trace connects in exactly two directions and that connections are mutual, then
sum print times: base[c] * (1 + row + 1000*col).
"""
import sys

UP, DOWN, LEFT, RIGHT = 0, 1, 2, 3
SHAPES = {
    "|": {UP, DOWN},
    "-": {LEFT, RIGHT},
    "F": {DOWN, RIGHT},
    "7": {DOWN, LEFT},
    "L": {UP, RIGHT},
    "J": {UP, LEFT},
}
BASE = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
ALL = sorted(SHAPES)
DR = {UP: (-1, 0), DOWN: (1, 0), LEFT: (0, -1), RIGHT: (0, 1)}
OPP = {UP: DOWN, DOWN: UP, LEFT: RIGHT, RIGHT: LEFT}


def deduce(lines):
    grid = [list(row) for row in lines]
    h, w = len(grid), len(grid[0])
    # candidates[r][c] = set of possible shape chars; empty set for obstructions
    cand = []
    for r in range(h):
        row = []
        for c in range(w):
            ch = grid[r][c]
            if ch == "#":
                row.append(frozenset())
            elif ch in SHAPES:
                row.append(frozenset({ch}))
            else:
                row.append(frozenset(ALL))
        cand.append(row)

    def possible(r, c, ch):
        # Pairwise constraint per direction: this tile connects toward the
        # neighbour iff that neighbour can connect back toward this tile.
        for d in (UP, DOWN, LEFT, RIGHT):
            nr, nc = r + DR[d][0], c + DR[d][1]
            inside = 0 <= nr < h and 0 <= nc < w
            neighbor_shapes = cand[nr][nc] if inside else frozenset()
            if d in SHAPES[ch]:
                if not any(OPP[d] in SHAPES[nch] for nch in neighbor_shapes):
                    return False
            elif neighbor_shapes and not any(
                OPP[d] not in SHAPES[nch] for nch in neighbor_shapes
            ):
                # every candidate of the neighbour connects into us, so we
                # would be forced to connect back.
                return False
        return True

    # arc consistency to fixpoint
    changed = True
    while changed:
        changed = False
        for r in range(h):
            for c in range(w):
                if not cand[r][c] or len(cand[r][c]) == 1:
                    continue
                keep = frozenset(ch for ch in cand[r][c] if possible(r, c, ch))
                if keep != cand[r][c]:
                    cand[r][c] = keep
                    changed = True

    out = []
    total = 0
    inconsistent = 0
    undetermined = 0
    for r in range(h):
        row = []
        for c in range(w):
            ch = grid[r][c]
            if len(cand[r][c]) == 1:
                ch = next(iter(cand[r][c]))
            elif ch in SHAPES:
                # an input trace whose candidate set was pruned away entirely is
                # inconsistent with the stated rules; keep the printed tile.
                inconsistent += 1
                ch = grid[r][c]
            elif ch == ".":
                undetermined += 1
            row.append(ch)
            if ch in BASE:
                total += BASE[ch] * (1 + r + 1000 * c)
        out.append("".join(row))
    print(
        f"# inconsistent given tiles: {inconsistent}; undetermined damaged tiles: {undetermined}",
        file=sys.stderr,
    )
    return "\n".join(out), total


def main(argv):
    path = argv[1] if len(argv) > 1 else "input.txt"
    lines = [ln for ln in open(path).read().splitlines() if ln]
    deduced, p1 = deduce(lines)
    print(deduced, file=sys.stderr)
    print(f"p1 {p1}")
    import loop_solve

    grid, p2, ok, why = loop_solve.solve(lines)
    print(grid, file=sys.stderr)
    print(f"# part two verified: {ok} ({why})", file=sys.stderr)
    print(f"p2 {p2}")


if __name__ == "__main__":
    main(sys.argv)
