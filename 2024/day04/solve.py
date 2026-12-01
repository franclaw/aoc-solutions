import sys

def load(p): return [l.rstrip('\n') for l in open(p) if l.strip()]

def count_xmas(g):
    H,W=len(g),len(g[0]); dirs=[(0,1),(1,0),(1,1),(-1,1),(0,-1),(-1,0),(-1,-1),(1,-1)]
    n=0
    for r in range(H):
        for c in range(W):
            if g[r][c]!='X': continue
            for dr,dc in dirs:
                cells=[(r+dr*i,c+dc*i) for i in range(4)]
                if all(0<=rr<H and 0<=cc<W and g[rr][cc]==w for (rr,cc),w in zip(cells,'XMAS')):
                    n+=1
    return n

def count_mas_x(g):
    # Part 2 (2024 day4): 'A' center with MAS or SAM on both diagonals
    H,W=len(g),len(g[0]); n=0
    for r in range(1,H-1):
        for c in range(1,W-1):
            if g[r][c]!='A': continue
            d1=g[r-1][c-1]+g[r][c]+g[r+1][c+1]   # TL-BR
            d2=g[r-1][c+1]+g[r][c]+g[r+1][c-1]   # TR-BL
            if d1 in ('MAS','SAM') and d2 in ('MAS','SAM'): n+=1
    return n

if __name__=='__main__':
    g=load(sys.argv[1])
    print('p1', count_xmas(g))
    print('p2', count_mas_x(g))
