import sys

def parse(text):
    grid_s, moves_s = text.split('\n\n')
    grid=[list(l) for l in grid_s.split('\n')]
    moves=[c for c in moves_s if c in '<>^v']
    return grid, moves

D={'<':(0,-1),'>':(0,1),'^':(-1,0),'v':(1,0)}

def simulate(grid, moves):
    R=len(grid); C=len(grid[0])
    ri,ci=next((r,c) for r in range(R) for c in range(C) if grid[r][c]=='@')
    for m in moves:
        dr,dc=D[m]
        # collect chain of consecutive boxes from robot's next cell
        chain=[]
        r,c=ri+dr,ci+dc
        while 0<=r<R and 0<=c<C and grid[r][c]=='O':
            chain.append((r,c)); r+=dr; c+=dc
        if not (0<=r<R and 0<=c<C) or grid[r][c]=='#': continue
        # move robot+chain forward by one cell
        cells=[(ri,ci)]+chain+[(r,c)]
        for k in range(len(cells)-1,0,-1):
            fr,fc=cells[k-1]
            tr,tc=cells[k]
            grid[tr][tc]=grid[fr][fc]
        grid[ri][ci]='.'
        ri,ci=cells[1]
    return grid

def gps_sum(grid):
    return sum(100*r+c for r in range(len(grid)) for c in range(len(grid[0])) if grid[r][c]=='O')

if __name__=='__main__':
    grid,moves=parse(open(sys.argv[1]).read())
    grid=simulate(grid,moves)
    print('p1', gps_sum(grid))
    print('p2 pending')
