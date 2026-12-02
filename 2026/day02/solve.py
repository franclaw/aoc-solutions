import sys, re

PAT='roygbv'
IDX={c:i for i,c in enumerate(PAT)}

def dist(program, start=0):
    p=start; total=0
    for c in program:
        d=(IDX[c]-p)%6
        total += d if d else 6
        p=IDX[c]
    return total

from collections import Counter

def rearranged_dist(program, start=0):
    cnt=Counter(program); p=start; total=0
    while cnt:
        best=None
        for c,n in cnt.items():
            if n<=0: continue
            d=(IDX[c]-p)%6; d=d if d else 6
            if best is None or d>best[0]: best=(d,c)
        d,c=best; total+=d; p=IDX[c]; cnt[c]-=1
        if cnt[c]==0: del cnt[c]
    return total

if __name__=='__main__':
    if sys.argv[1]=='puzzle.md':
        # examples from text
        for prog,exp in [('obbvb',16),('roygbv',11),('vbgyor',30),('vvvvvv',35)]:
            got=dist(prog)
            print(f'example {prog} = {got} (expect {exp})', 'OK' if got==exp else 'FAIL')
        for prog,exp in [('rybryb',32),('vrvbvg',33),('groovyyoyo',55),('roygbvroygbvroygbv',103)]:
            got=rearranged_dist(prog)
            print(f'p2 example {prog} = {got} (expect {exp})', 'OK' if got==exp else 'FAIL')
    else:
        prog=open(sys.argv[1]).read().strip()
        print('p1', dist(prog))
        print('p2', rearranged_dist(prog))
