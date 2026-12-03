#!/usr/bin/env python3
"""Day 3: Foggy Forest — count grid-aligned squares whose four corners are trees."""
import sys
from collections import defaultdict


def load(path):
    with open(path) as f:
        return [line.rstrip("\n") for line in f if line.strip() != ""]


def solve(lines):
    rows = len(lines)
    cols = len(lines[0]) if rows else 0
    by_row = defaultdict(set)
    for r, line in enumerate(lines):
        for c, ch in enumerate(line):
            if ch == "#":
                by_row[r].add(c)

    total = 0
    row_pairs = []
    for a in range(rows):
        ra = sorted(by_row[a])
        if not ra:
            continue
        for b in range(a + 1, rows):
            rb = sorted(by_row[b])
            if not rb:
                continue
            inter = sorted(set(ra) & set(rb))
            if len(inter) < 2:
                continue
            # every pair of common columns with matching row gap forms a square
            d = b - a
            for i in range(len(inter)):
                for j in range(i + 1, len(inter)):
                    if inter[j] - inter[i] == d:
                        total += 1
            row_pairs.append((a, b, inter))
    return total


EXAMPLES = [
    ("#...#\n.....\n.....\n.....\n#...#", 1),
    (".#..#\n.....\n.....\n.#..#\n.....", 1),
    (".....\n.....\n.##..\n.##..\n.....", 1),
    ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 1),
    ("#..#\n.##.\n.##.\n#..#", 2),
    ("#...#\n.....\n..#.#\n.....\n#.#.#", 2),
    ("#...#..\n.......\n..#...#\n.......\n#...#..\n.......\n..#...#", 2),
    (".##..\n.##.#\n.....\n#.##.\n..##.", 2),
    ("#.#.#\n.....\n#.#.#\n.....\n#.#.#", 5),
    ("#####\n#####\n#####\n#####\n#####", 30),
]


def main():
    argv = sys.argv[1:]
    if argv == ["--examples"]:
        ok = True
        for i, (text, expected) in enumerate(EXAMPLES):
            got = solve(text.split("\n"))
            flag = "OK" if got == expected else "FAIL"
            if got != expected:
                ok = False
            print(f"example {i+1}: expected {expected} got {got} {flag}")
        sys.exit(0 if ok else 1)

    path = argv[0] if argv else "input.txt"
    print("p1", solve(load(path)))


if __name__ == "__main__":
    main()
