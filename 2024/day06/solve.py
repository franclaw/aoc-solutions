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

def candidates():
    # a new obstacle can only matter if the guard would walk into it:
    # cells directly in front of the guard at some state of the original walk
    pos=gpos; d=gd; cands=set()
    while True:
        nr,nc=pos[0]+dr[d][0], pos[1]+dr[d][1]
        if 0<=nr<H and 0<=nc<W and grid[nr][nc]=='#':
            d=(d+1)%4
        else:
            if not (0<=nr<H and 0<=nc<W): return cands
            cands.add((nr,nc))
            pos=(nr,nc)

if __name__=='__main__':
    visited,looped=simulate()
    print('p1', len(visited), 'looped' if looped else 'exited')
    n=0
    for cand in candidates():
        if cand==gpos: continue
        _,lp=simulate(cand)
        if lp: n+=1
    print('p2', n)
