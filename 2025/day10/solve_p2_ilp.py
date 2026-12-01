import re
import pulp

def solve_line(line):
    tgt=[int(x) for x in re.search(r'\{([\d,]+)\}',line).group(1).split(',')]
    n=len(tgt)
    btns=[]
    for g in re.findall(r'\(([\d,]*)\)',line):
        v=[0]*n
        for d in g.split(','):
            if d: v[int(d)]=1
        btns.append(v)
    prob=pulp.LpProblem('m', pulp.LpMinimize)
    xs=[pulp.LpVariable(f'x{j}', lowBound=0, cat='Integer') for j in range(len(btns))]
    prob += pulp.lpSum(xs)
    for i in range(n):
        prob += pulp.lpSum(xs[j]*btns[j][i] for j in range(len(btns))) == tgt[i]
    st=pulp.PULP_CBC_CMD(msg=0)
    r=prob.solve(st)
    if pulp.LpStatus[st] if False else pulp.LpStatus[r]!='Optimal':
        return None
    return int(round(pulp.value(prob.objective)))

ex="""[.##.] (3) (1,3) (2) (2,3) (0,2) (0,1) {3,5,4,7}
[...#.] (0,2,3,4) (2,3) (0,4) (0,1,2) (1,2,3,4) {7,5,12,7,2}
[.###.#] (0,1,2,3,4) (0,3,4) (0,1,2,4,5) (1,2) {10,11,11,5,10,5}"""
tot=0
for l in ex.strip().split('\n'):
    v=solve_line(l); print('ex line', v, flush=True); assert v is not None; tot+=v
print('example', tot)
assert tot==33, tot
total=0
for idx,l in enumerate(open('input.txt')):
    v=solve_line(l)
    if v is None: print('INFEASIBLE', idx, flush=True); break
    total+=v
    print(f'line {idx+1}: {v}', flush=True)
print('personal', total, flush=True)
