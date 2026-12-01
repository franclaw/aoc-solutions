import sys

grid=[l.rstrip('\n') for l in open(sys.argv[1]) if l.strip('\n')]
H=len(grid); W=max(len(r) for r in grid)
grid=[r.ljust(W) for r in grid]

def regions(p2=False):
    seen=[[False]*W for _ in range(H)]
    total=0
    for r in range(H):
        for c in range(W):
            if seen[r][c]: continue
            plant=grid[r][c]; cells=[]; stack=[(r,c)]
            seen[r][c]=True
            while stack:
                x,y=stack.pop(); cells.append((x,y))
                for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                    nx,ny=x+dx,y+dy
                    if 0<=nx<H and 0<=ny<W and not seen[nx][ny] and grid[nx][ny]==plant:
                        seen[nx][ny]=True; stack.append((nx,ny))
            area=len(cells)
            if not p2:
                perim=sum(1 for (x,y) in cells for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))
                          if not (0<=x+dx<H and 0<=y+dy<W and grid[x+dx][y+dy]==plant))
                total += area*perim
            else:
                # sides = number of corners of the region polygon;
                # count corners via the classic "turn" rule over each cell's corners
                cs=set(cells)
                corners=0
                rs={x for x,_ in cs}; ncols={y for _,y in cs}
                for vr in (min(rs), *sorted({x+1 for x in rs})): pass
                for vr in range(min(rs), max(rs)+2):
                    for vc in range(min(ncols), max(ncols)+2):
                        A=(vr-1,vc-1) in cs; B=(vr-1,vc) in cs
                        C=(vr,vc-1) in cs; D=(vr,vc) in cs
                        n=A+B+C+D
                        if n==1 or n==3: corners+=1
                        elif n==2 and ((A and D) or (B and C)): corners+=2
                total += area*corners
    return total

if __name__=='__main__':
    print('p1', regions(False))
    print('p2', regions(True))
