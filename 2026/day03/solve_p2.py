#!/usr/bin/env python3
"""Day 3 p2: count squares (ANY rotation) whose four corners are trees.

Method: for each ordered pair (A,B) treat AB as one directed edge; the other two
corners are C=B+rot90(B-A), D=A+rot90(B-A). Count when both exist. Every square
is found once per directed edge (4) -> divide by 4. Axis-aligned squares are a
special case and are counted by the same loop.
"""
import sys
from itertools import permutations


def load(path):
    with open(path) as f:
        return [line.rstrip("\n") for line in f if line.strip() != ""]


def solve(lines):
    pts = {(r, c) for r, line in enumerate(lines) for c, ch in enumerate(line) if ch == "#"}
    s = 0
    for (ar, ac), (br, bc) in permutations(pts, 2):
        dr, dc = br - ar, bc - ac
        # rotate edge by -90 deg: (dr,dc) -> (dc,-dr)
        cr, cc = br + dc, bc - dr
        dr2, dc2 = ar + dc, ac - dr
        if (cr, cc) in pts and (dr2, dc2) in pts:
            s += 1
    return s // 4


if __name__ == "__main__":
    argv = sys.argv[1:]
    if argv == ["--examples"]:
        import re
        t = open("puzzle_p2.md").read()
        blocks = re.findall(r"((?:^[.#]{4,}\n)+)", t, flags=re.M)
        expected = [1, 1, 1, 1, 6, 6, 5, 196]
        ok = True
        for i, (b, exp) in enumerate(zip(blocks, expected)):
            got = solve(b.rstrip("\n").split("\n"))
            flag = "OK" if got == exp else "FAIL"
            if got != exp:
                ok = False
            print(f"example {i+1}: expected {exp} got {got} {flag}")
        sys.exit(0 if ok else 1)
    print("p2", solve(load(argv[0] if argv else "input.txt")))
