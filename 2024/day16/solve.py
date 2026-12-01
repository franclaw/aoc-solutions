import heapq, re, sys

def parse(text):
    grids=[]; cur=[]
    for l in text.split('\n'):
        if len(l)>=3 and l.startswith('#') and l.endswith('#') and set(l)<={'#','.','S','E'}:
            cur.append(l)
        else:
            if len(cur)>=3: grids.append(cur)
            cur=[]
    if len(cur)>=3: grids.append(cur)
    return grids

DIR=[(0,1),(1,0),(0,-1),(-1,0)]  # E S W N

def best(grid):
    R=len(grid); C=len(grid[0])
    sr,sc=next((r,c) for r in range(R) for c in range(C) if grid[r][c]=='S')
    dist={}
    pq=[(0,sr,sc,0)]
    while pq:
        d,r,c,h=heapq.heappop(pq)
        if (r,c,h) in dist: continue
        dist[(r,c,h)]=d
        if grid[r][c]=='E': return d
        for nh in ((h-1)%4,(h+1)%4):
            key=(r,c,nh)
            if key not in dist: heapq.heappush(pq,(d+1000,r,c,nh))
        dr,dc=DIR[h]
        nr,nc=r+dr,c+dc
        if grid[nr][nc]!='#':
            key=(nr,nc,h)
            if key not in dist: heapq.heappush(pq,(d+1,nr,nc,h))
    return None

if __name__=='__main__':
    if sys.argv[1]=='--example':
        for i,g in enumerate(parse(open(sys.argv[2]).read()),1):
            print(f'example {i}:', best(g))
    else:
        grid=[list(l) for l in open(sys.argv[1]).read().split('\n') if l.startswith('#')]
        print('p1', best(grid))
        print('p2 pending')
