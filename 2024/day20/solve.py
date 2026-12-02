import sys, re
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
        # extract all full grid maps from text; use the one containing S
        maps=[]; cur=[]
        for l in txt.split('\n'):
            if re.match(r'^[.#SE1-9]+$', l) and '#' in l: cur.append(l)
            else:
                if len(cur)>=3: maps.append('\n'.join(cur))
                cur=[]
        if len(cur)>=3: maps.append('\n'.join(cur))
        ex=next(m for m in maps if 'S' in m)
        dist=load(ex)
        cnt=cheats(dist,2)
        print('p1 example (>=50)', sum(v for k,v in cnt.items() if k>=50))
        cnt2=cheats(dist,20)
        exp={50:32,52:31,54:29,56:39,58:25,60:23,62:20,64:19,66:12,68:14,70:12,72:22,74:4,76:3}
        ok=all(cnt2.get(t,0)==n for t,n in exp.items())
        print('p2 example exact-count table:', 'OK' if ok else 'FAIL')
    else:
        dist=load(txt)
        cnt=cheats(dist,2)
        print('p1', sum(v for k,v in cnt.items() if k>=100))
        cnt2=cheats(dist,20)
        print('p2', sum(v for k,v in cnt2.items() if k>=100))
