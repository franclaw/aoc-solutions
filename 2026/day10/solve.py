#!/usr/bin/env python3
import sys
from collections import deque
from itertools import permutations

def regions(text):
    for chunk in text.split("\n\n"):
        lines = [l for l in chunk.splitlines() if l.strip()]
        if lines:
            yield lines

def solve_region(grid):
    H, W = len(grid), len(grid[0])
    robots = [(r, c) for r in range(H) for c in range(W) if grid[r][c] == '@']
    shelters = [(r, c) for r in range(H) for c in range(W) if grid[r][c] == 'S']
    def bfs(start):
        dist = {start: 0}
        q = deque([start])
        while q:
            r, c = q.popleft()
            for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
                nr, nc = r+dr, c+dc
                if 0 <= nr < H and 0 <= nc < W and grid[nr][nc] != '#' and (nr,nc) not in dist:
                    dist[(nr,nc)] = dist[(r,c)] + 1
                    q.append((nr,nc))
        return dist
    D = [bfs(r) for r in robots]
    n = len(robots)
    best = None
    def rec(i, used, cost):
        nonlocal best
        if best is not None and cost >= best:
            return
        if i == n:
            best = cost
            return
        for j in range(n):
            if used & (1 << j):
                continue
            d = D[i].get(shelters[j])
            if d is None:
                continue
            rec(i+1, used | (1 << j), cost + d)
    rec(0, 0, 0)
    return best

def main(path):
    text = open(path).read()
    total = 1
    for reg in regions(text):
        total *= solve_region(reg)
    print(f"p1 {total}")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "input.txt")
