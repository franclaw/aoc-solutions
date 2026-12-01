import sys

grid=[list(l.rstrip('\n')) for l in open(sys.argv[1]) if l.strip()]
H,W=len(grid),len(grid[0])
for r in range(H):
    for c in range(W):
        if grid[r][c] in '^>v<': gpos=(r,c); gd='^>v<'.index(grid[r][c]); break
    else: continue
    break

dr=[(-1,0),(0,1),(1,0),(0,-1)]  # ^ > v <

def simulate(obstacle=None):
    # returns (visited_set, looped)
    pos=(gpos); d=gd; visited={pos}; seen_states={(pos,d)}
    while True:
        nr,nc=pos[0]+dr[d][0], pos[1]+dr[d][1]
        blocked = (0<=nr<H and 0<=nc<W) and (grid[nr][nc]=='#' or (nr,nc)==obstacle)
        if blocked:
            d=(d+1)%4
        else:
            if not (0<=nr<H and 0<=nc<W): return visited, False
            pos=(nr,nc); visited.add(pos)
            if (pos,d) in seen_states: return visited, True
            seen_states.add((pos,d))

if __name__=='__main__':
    visited,looped=simulate()
    print('p1', len(visited), 'looped' if looped else 'exited')
