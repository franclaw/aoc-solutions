import re, sys
sys.setrecursionlimit(100000)
from functools import lru_cache

def solve_line(line):
    tgt=tuple(int(x) for x in re.search(r'\{([\d,]+)\}',line).group(1).split(','))
    n=len(tgt)
    btns=[]
    for g in re.findall(r'\(([\d,]*)\)',line):
        v=[0]*n
        for d in g.split(','):
            if d: v[int(d)]=1
        btns.append(tuple(v))
    cover=[[b for b,v in enumerate(btns) if v[i]] for i in range(n)]
    for i in range(n):
        if tgt[i] and not cover[i]: return None
    memo={}
    def f(res):
        if res in memo: return memo[res]
        try: i=next(k for k,v in enumerate(res) if v>0)
        except StopIteration: return 0
        best=2**31-1
        lo=max(res)
        for b in cover[i]:
            v=btns[b]
            if any(res[k]-v[k]<0 for k in range(n)): continue
            nr=tuple(res[k]-v[k] for k in range(n))
            sub=f(nr)
            if sub+1<best:
                best=sub+1
                if best==lo: break
        memo[res]=best
        return best
    return f(tgt)

ex="""[.##.] (3) (1,3) (2) (2,3) (0,2) (0,1) {3,5,4,7}
[...#.] (0,2,3,4) (2,3) (0,4) (0,1,2) (1,2,3,4) {7,5,12,7,2}
[.###.#] (0,1,2,3,4) (0,3,4) (0,1,2,4,5) (1,2) {10,11,11,5,10,5}"""
print('example', sum(solve_line(l) for l in ex.strip().split('\n')), flush=True)
total=0
for idx,l in enumerate(open('input.txt')):
    r=solve_line(l)
    if r is None: print('INFEASIBLE line', idx, flush=True); break
    total+=r
    print(f'line {idx+1}: {r} (running {total})', flush=True)
print('personal', total, flush=True)
