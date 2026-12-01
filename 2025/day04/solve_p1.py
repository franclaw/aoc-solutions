#!/usr/bin/env python3
import sys

EXAMPLE = """..@@.@@@@.
@@@.@.@.@@
@@@@@.@.@@
@.@@@@..@.
@@.@@@@.@@
.@@@@@@@.@
.@.@.@.@@@
@.@@@.@@@@
.@@@@@@@@.
@.@.@@@.@."""

def count_accessible(grid):
    rows = len(grid)
    cols = len(grid[0])
    total = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != '@':
                continue
            adj = 0
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if dr == 0 and dc == 0:
                        continue
                    rr, cc = r + dr, c + dc
                    if 0 <= rr < rows and 0 <= cc < cols and grid[rr][cc] == '@':
                        adj += 1
            if adj < 4:
                total += 1
    return total

def main():
    ex = [line for line in EXAMPLE.splitlines() if line]
    ex_count = count_accessible(ex)
    print(f"example: {ex_count} (expected 13) -> {'PASS' if ex_count == 13 else 'FAIL'}")
    if ex_count != 13:
        sys.exit(1)
    path = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    with open(path) as f:
        grid = [line.rstrip("\n") for line in f if line.strip()]
    ans = count_accessible(grid)
    print(f"answer: {ans}")

if __name__ == "__main__":
    main()
