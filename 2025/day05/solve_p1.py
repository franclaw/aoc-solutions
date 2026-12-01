#!/usr/bin/env python3
import sys

EXAMPLE = """3-5
10-14
16-20
12-18

1
5
8
11
17
32
"""

def solve(text):
    blank = text.strip().split("\n\n")
    ranges = []
    ids = []
    for line in (l.strip() for l in text.splitlines() if l.strip()):
        if "-" in line:
            a, b = line.split("-")
            ranges.append((int(a), int(b)))
        else:
            ids.append(int(line))
    fresh = 0
    for x in ids:
        if any(a <= x <= b for a, b in ranges):
            fresh += 1
    return fresh

if __name__ == "__main__":
    ex = solve(EXAMPLE)
    assert ex == 3, f"Example check failed: got {ex}, expected 3"
    print("example OK: 3", file=sys.stderr)
    path = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    with open(path) as f:
        print(solve(f.read()))
