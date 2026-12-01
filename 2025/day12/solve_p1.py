#!/usr/bin/env python3
"""Day 12 solver.
Part 1: count regions whose presents fit.
Part 2: for regions that DON'T fit, the largest region area (or whatever the puzzle asks; adapt).
Model: for each shape s and each placement p (deduped under rotations/flips) a binary var;
per-cell capacity <=1; sum over placements of s == required count.
"""
import re, sys, os, time

def parse(text):
    lines=text.splitlines()
    shapes=[]; cur=None
    for l in lines:
        m=re.match(r'^(\d+):$',l.strip())
        if m: cur=[]; shapes.append(cur); continue
        if re.match(r'^\d+x\d+:',l): cur=None; continue
        if cur is not None and l and l[0] in '#.': cur.append(l)
    regions=[]
    for l in lines:
        m=re.match(r'^(\d+)x(\d+): ([\d ]+)$',l)
        if m:
            regions.append((int(m[1]),int(m[2]),[int(x) for x in m[3].split()]))
    return shapes,regions

def placements(shape,W,H):
    cells=frozenset((x,y) for y,row in enumerate(shape) for x,c in enumerate(row) if c=='#')
    seen=set(); res=[]
    cur=cells
    for _ in range(4):
        for cs in (cur, frozenset((-x,y) for x,y in cur)):
            xs=[p[0] for p in cs]; ys=[p[1] for p in cs]
            norm=frozenset((x-min(xs),y-min(ys)) for x,y in cs)
            if norm in seen: continue
            seen.add(norm)
            w=max(x for x,_ in norm)+1; h=max(y for _,y in norm)+1
            for dy in range(H-h+1):
                for dx in range(W-w+1):
                    res.append(frozenset((x+dx,y+dy) for x,y in norm))
        cur=frozenset((y,-x) for x,y in cur)
    # dedupe identical cell-sets (symmetric shapes)
    return list(set(res))

def feasible(shapes, W,H, reqs, cp_model, hint_limit=0):
    from ortools.sat.python import cp_model as _cm
    shape_req=[(s,r) for s,r in zip(shapes, reqs) if r>0]
    model=_cm.CpModel()
    total_cells=W*H
    cellcount={}
    allvars_by_cell={}
    placed=[]
    for si,(sh,rq) in enumerate(shape_req):
        pl=placements(sh,W,H)
        if len(pl)<rq: return False
        vs=[model.NewBoolVar(f'p{si}_{i}') for i in range(len(pl))]
        model.Add(sum(vs)==rq)
        for v,p in zip(vs,pl):
            for c in p:
                allvars_by_cell.setdefault(c,[]).append(v)
    for c,vs in allvars_by_cell.items():
        model.Add(sum(vs)<=1)
    solver=_cm.CpSolver()
    solver.parameters.max_time_in_seconds=20
    solver.parameters.num_search_workers=8
    st=solver.Solve(model)
    if st in (_cm.OPTIMAL,_cm.FEASIBLE): return True
    if st==_cm.INFEASIBLE: return False
    return None  # unknown/timeout

def main():
    import sys
    from ortools.sat.python import cp_model
    path=sys.argv[1]
    shapes,regions=parse(open(path).read())
    fit=0; unknown=0
    results_path='results.tsv'
    done={}
    if os.path.exists(results_path):
        for l in open(results_path):
            try:
                i,v=l.split()
                done[int(i)]=v
            except ValueError:
                pass
        print(f'resuming: {len(done)} regions already decided',flush=True)
    out=open(results_path,'a')
    t0=time.time()
    for i,(W,H,reqs) in enumerate(regions):
        if i in done:
            if done[i]=='fit': fit+=1
            continue
        need=sum(sum(r.count('#') for r in sh)*rq for sh,rq in zip(shapes,reqs))
        if need>W*H:
            ok=False
        else:
            ok=feasible(shapes,W,H,reqs,cp_model)
        if ok is None: unknown+=1; print(f'region {i}: UNKNOWN',flush=True)
        else:
            out.write(f'{i} {"fit" if ok else "no"}\n'); out.flush()
            if ok: fit+=1
        if i%20==0: print(f'progress {i}/{len(regions)} fit={fit} unknown={unknown} {time.time()-t0:.0f}s',flush=True)
    print('FITTING:',fit,'UNKNOWN:',unknown, 'of', len(regions))

if __name__=='__main__':
    main()
