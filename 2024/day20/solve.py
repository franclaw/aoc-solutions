import sys
from collections import deque, Counter

def load(text):
    grid=[list(l) for l in text.strip().split('\n')]
    R=len(grid); C=len(grid[0])
    S=next((r,c) for r in range(R) for c in range(C) if grid[r][c]=='S')
    dist={S:0}
    q=deque([S])
    while q:
        r,c=q.popleft()
        for dr,dc in ((1,0),(-1,0),(0,1),(0,-1)):
            nr,nc=r+dr,c+dc
            if 0<=nr<R and 0<=nc<C and grid[nr][nc]!='#' and (nr,nc) not in dist:
                dist[(nr,nc)]=dist[(r,c)]+1; q.append((nr,nc))
    return dist

def cheats(dist, maxdur):
    cnt=Counter()
    for (r,c),t0 in dist.items():
        for dr in range(-maxdur,maxdur+1):
            for dc in range(-maxdur+abs(dr), maxdur-abs(dr)+1):
                if dc==0 and dr==0: continue
                tgt=(r+dr,c+dc)
                t1=dist.get(tgt)
                if t1 is None or t1<=t0: continue
                save=(t1-t0)-(abs(dr)+abs(dc))
                if save>0: cnt[save]+=1
    return cnt

if __name__=='__main__':
    txt=open(sys.argv[1]).read()
    if sys.argv[1]=='puzzle.md':
        # first fenced 15x15 example map
        import re
        m=re.search(r'(#+\n(?:#.*#\n)+#+)', txt)
        dist=load(m.group(1))
        cnt=cheats(dist,2)
        print({k:v for k,v in sorted(cnt.items())})
        print('p1', sum(v for k,v in cnt.items() if k>=100))
    else:
        dist=load(txt)
        cnt=cheats(dist,2)
        print('p1', sum(v for k,v in cnt.items() if k>=100))
        print('p2 pending')
