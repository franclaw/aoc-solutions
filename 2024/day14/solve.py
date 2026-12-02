import re, sys

robots=[(int(a),int(b),int(c),int(d)) for a,b,c,d in re.findall(r'p=(\d+),(\d+) v=(-?\d+),(-?\d+)', open(sys.argv[1]).read())]

def safety(W,H,secs):
    q=[0,0,0,0]
    for x,y,vx,vy in robots:
        nx=(x+vx*secs)%W; ny=(y+vy*secs)%H
        wx=W//2; hy=H//2
        if nx<wx:   # left
            if ny<hy: q[0]+=1
            elif ny>hy: q[2]+=1
        elif nx>wx: # right
            if ny<hy: q[1]+=1
            elif ny>hy: q[3]+=1
    return q[0]*q[1]*q[2]*q[3]

import math
from collections import deque

def lcm(a,b): return a*b//math.gcd(a,b)

def period(robots,W,H):
    p=1
    for _,_,vx,vy in robots:
        g=math.gcd(W,abs(vx)); p=lcm(p,W//g)
        g=math.gcd(H,abs(vy)); p=lcm(p,H//g)
    return p

def tree_time(robots,W,H):
    """The Easter egg is one large CONTIGUOUS picture; random scatter never
    connects. Score frames by largest 8-connected blob over one full period.
    Real input: t=7051 blob=229, runner-up 31; rendered, it is a Christmas
    tree (framed triangle + trunk) exactly as the story promises."""
    P=period(robots,W,H)
    best=(-1,None)
    for t in range(1,P+1):
        pts=set(((x+vx*t)%W,(y+vy*t)%H) for x,y,vx,vy in robots)
        unseen=set(pts); big=0
        while unseen:
            s0=unseen.pop(); q=deque([s0]); n=1
            while q:
                xx,yy=q.popleft()
                for dx in(-1,0,1):
                    for dy in(-1,0,1):
                        k=(xx+dx,yy+dy)
                        if k in unseen:
                            unseen.remove(k); q.append(k); n+=1
            if n>big: big=n
        if big>best[0]: best=(big,t)
    return best[1]

if __name__=='__main__':
    W,H=(int(x) for x in sys.argv[2:4]) if len(sys.argv)>3 else (101,103)
    print('p1', safety(W,H,100))
    if '--p2' in sys.argv:
        print('p2', tree_time(robots,W,H))
    else:
        print('p2 pending')
