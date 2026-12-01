#!/usr/bin/env python3
"""Advent of Code 2025 Day 8 Part 1: connect the N closest pairs, multiply 3 largest circuits."""
import sys
from itertools import combinations


def solve(points, n_connections):
    n = len(points)
    # All pairwise squared distances (exact integers, avoids float issues)
    dists = []
    for i, j in combinations(range(n), 2):
        dx = points[i][0] - points[j][0]
        dy = points[i][1] - points[j][1]
        dz = points[i][2] - points[j][2]
        dists.append((dx * dx + dy * dy + dz * dz, i, j))
    dists.sort(key=lambda t: t[0])

    parent = list(range(n))
    size = [1] * n

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    connections = 0
    for _, i, j in dists:
        if connections >= n_connections:
            break
        ri, rj = find(i), find(j)
        if ri == rj:
            continue
        if size[ri] < size[rj]:
            ri, rj = rj, ri
        parent[rj] = ri
        size[ri] += size[rj]
        connections += 1

    sizes = sorted((size[find(k)] for k in range(n) if find(k) == k), reverse=True)
    # safer: collect roots properly
    roots = {}
    for k in range(n):
        roots[find(k)] = roots.get(find(k), 0) + 1
    sizes = sorted(roots.values(), reverse=True)
    prod = sizes[0] * sizes[1] * sizes[2]
    return prod


def parse(text):
    pts = []
    for line in text.splitlines():
        line = line.strip()
        if line:
            x, y, z = (int(v) for v in line.split(","))
            pts.append((x, y, z))
    return pts


EXAMPLE = """\
162,817,812
57,618,57
906,360,560
592,479,940
352,342,300
466,668,158
542,29,236
431,825,988
739,650,466
52,470,668
216,146,977
819,987,18
117,168,530
805,96,715
346,949,466
970,615,88
941,993,340
862,61,35
984,92,344
425,690,689"""


def main():
    ex_pts = parse(EXAMPLE)
    ex_answer = solve(ex_pts, 10)
    ok = ex_answer == 40
    print(f"example check: expected 40, got {ex_answer} -> {'PASS' if ok else 'FAIL'}", file=sys.stderr)
    if not ok:
        sys.exit(1)
    path = sys.argv[1] if len(sys.argv) > 1 else "/home/fduvivier/.openclaw/workspace/aoc2025/day08/input.txt"
    pts = parse(open(path).read())
    ans = solve(pts, 1000)
    print(ans)


if __name__ == "__main__":
    main()
