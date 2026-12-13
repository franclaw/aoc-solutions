#!/usr/bin/env python3
"""Day 12 p1 candidate, via the hierarchical live-port model (see REPORT.md).

Self-checks: first reproduces the example's stated k=8 answer 19472200 (level 10)
and its brute-force-verified smaller levels, then prints the real-input answer.

usage: python3 p1.py [root] [level]      (defaults: T, 10)
"""
import sys

import hier_d
from hier import dec, NORTH, SOUTH, WEST, EAST

INF = hier_d.INF


def answer_for(rooms, root, level):
    m = len(rooms[root][0])
    tbl = hier_d.build_tables(rooms, 1)
    for lvl in range(2, level + 1):
        tbl = {r: hier_d.compose_dist(rooms[r][1], tbl, m ** (lvl - 2)) for r in rooms}
    ports, dist = tbl[root]
    return min((d for (a, b), d in dist.items()
                if dec(a)[0] == WEST and dec(b)[0] == EAST), default=None)


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "T"
    level = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    import core
    ex_rooms, ex_order = core.parse(open("example_1.txt").read())
    for lvl, want in ((2, 40), (3, 222), (4, 1168), (10, 19472200)):
        got = answer_for(ex_rooms, ex_order[0], lvl)
        print(f"check example level {lvl}: {got} (expect {want}) "
              f"{'OK' if got == want else 'FAIL'}", flush=True)
        assert got == want, "example self-check failed"
    rooms, order = core.parse(open("input.txt").read())
    print(f"real input, root '{root}', level {level} (= 8 recursive expansions):")
    print("p1", answer_for(rooms, root, level))
    print(f"(root '{order[0]}' = first block in the file gives:",
          answer_for(rooms, order[0], level), ")")


if __name__ == "__main__":
    main()
