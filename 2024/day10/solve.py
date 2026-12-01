import sys

grid=[[int(c) for c in l.strip()] for l in open(sys.argv[1]) if l.strip()]
H,W=len(grid),len(grid[0])
from functools import lru_cache

def score(p):
    # DFS counting distinct 9-endpoints reachable by strictly +1 steps
    seen9=set(); stack=[p]
    while stack:
        r,c=stack.pop()
        if grid[r][c]==9: seen9.add((r,c)); continue
        for dr,dc in ((1,0),(-1,0),(0,1),(0,-1)):
            nr,nc=r+dr,c+dc
            if 0<=nr<H and 0<=nc<W and grid[nr][nc]==grid[r][c]+1:
                stack.append((nr,nc))
    return len(seen9)

def rating(p):
    # DFS counting distinct trails
    total=0; stack=[p]
    while stack:
        r,c=stack.pop()
        if grid[r][c]==9: total+=1; continue
        for dr,dc in ((1,0),(-1,0),(0,1),(0,-1)):
            nr,nc=r+dr,c+dc
            if 0<=nr<H and 0<=nc<W and grid[nr][nc]==grid[r][c]+1:
                stack.append((nr,nc))
    return total

heads=[(r,c) for r in range(H) for c in range(W) if grid[r][c]==0]
print('p1', sum(score(p) for p in heads))
print('p2', sum(rating(p) for p in heads))
