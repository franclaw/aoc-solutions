import sys
from collections import defaultdict

grid=[l.rstrip('\n') for l in open(sys.argv[1]) if l.strip('\n')]
H=len(grid); W=max(len(r) for r in grid)
ants=defaultdict(list)
for r in range(H):
    for c,ch in enumerate(grid[r]):
        if ch!='.' and not ch.isspace(): ants[ch].append((r,c))

def inb(p): return 0<=p[0]<H and 0<=p[1]<W

def nodes(harmonic):
    anti=set()
    for freq,pos in ants.items():
        for i in range(len(pos)):
            for j in range(i+1,len(pos)):
                a,b=pos[i],pos[j]
                d=(b[0]-a[0], b[1]-a[1])
                if harmonic:
                    for start,step in ((a,(-d[0],-d[1])),(b,d)):
                        p=start
                        while inb(p):
                            anti.add(p)
                            p=(p[0]+step[0],p[1]+step[1])
                else:
                    for p in ((2*a[0]-b[0],2*a[1]-b[1]),(2*b[0]-a[0],2*b[1]-a[1])):
                        if inb(p): anti.add(p)
    return len(anti)

if __name__=='__main__':
    print('p1', nodes(False))
    print('p2', nodes(True))
