#!/usr/bin/env python3
import sys
import os
from collections import deque

WALL = '#'

def regions(text):
    for chunk in text.split("\n\n"):
        lines = [l for l in chunk.splitlines() if l.strip()]
        if lines:
            yield lines

def parse(grid):
    H, W = len(grid), len(grid[0])
    cells = {}
    for r in range(H):
        for c in range(W):
            if grid[r][c] != WALL:
                cells[(r, c)] = len(cells)
    robots = [cells[(r, c)] for r in range(H) for c in range(W) if grid[r][c] == '@']
    shelters = [cells[(r, c)] for r in range(H) for c in range(W) if grid[r][c] == 'S']
    n = len(cells)
    mv = []
    for r in range(H):
        for c in range(W):
            if (r, c) not in cells:
                continue
            row = []
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                row.append(cells.get((r + dr, c + dc), cells[(r, c)]))
            mv.append(row)
    # components
    comp = [-1] * n
    comps = []
    for s in range(n):
        if comp[s] >= 0:
            continue
        cid = len(comps)
        q = deque([s]); comp[s] = cid; cs = [s]
        while q:
            u = q.popleft()
            for v in set(mv[u]):
                if comp[v] < 0:
                    comp[v] = cid; q.append(v); cs.append(v)
        comps.append(cs)
    return n, mv, robots, shelters, comp

def p1_region(grid):
    n, mv, robots, shelters, comp = parse(grid)
    def bfs(start):
        dist = {start: 0}
        q = deque([start])
        while q:
            u = q.popleft()
            for v in set(mv[u]):
                if v not in dist:
                    dist[v] = dist[u] + 1
                    q.append(v)
        return dist
    D = [bfs(r) for r in robots]
    k = len(robots)
    best = [None]
    def rec(i, used, cost):
        if best[0] is not None and cost >= best[0]:
            return
        if i == k:
            best[0] = cost
            return
        for j in range(k):
            if used & (1 << j):
                continue
            d = D[i].get(shelters[j])
            if d is None:
                continue
            rec(i + 1, used | (1 << j), cost + d)
    rec(0, 0, 0)
    return best[0]

def p2_joint_tuple(n, mv, robots, shelters):
    k = len(robots)
    radices = []
    m = 1
    for _ in robots:
        radices.append(m)
        m *= n
    def pack(state):
        s = 0
        for i in range(k):
            s += radices[i] * state[i]
        return s
    goals = set()
    def rec(i, used, cur):
        if i == k:
            goals.add(pack(tuple(cur)))
            return
        for j in range(k):
            sh = shelters[j]
            if used & (1 << j) or sh in cur:
                continue
            cur.append(sh)
            rec(i + 1, used | (1 << j), cur)
            cur.pop()
    rec(0, 0, [])
    start = tuple(robots)
    sp = pack(start)
    if sp in goals:
        return 0
    seen = {sp}
    frontier = [start]
    depth = 0
    while frontier:
        depth += 1
        nxt = []
        for st in frontier:
            for d in range(4):
                ns = [mv[st[i]][d] for i in range(k)]
                p = 0
                for i in range(k):
                    p += radices[i] * ns[i]
                if p in seen:
                    continue
                if p in goals:
                    return depth
                seen.add(p)
                nxt.append(tuple(ns))
        frontier = nxt
    raise RuntimeError("unreachable")

def p2_subset_product(n, mv, robots, shelters):
    # valid only when each robot is alone in its component (robots never interact);
    # then word w solves iff for each i, delta({r_i}, w) contains its shelter.
    k = len(robots)
    sub_index = []
    trans = []
    starts = []
    goals = []
    for i, r0 in enumerate(robots):
        sh_bit = 1 << shelters[i]
        sid = {}
        tr = []
        q = deque()
        s0 = 1 << r0
        sid[s0] = 0; tr.append(None); q.append(s0)
        goal_ids = []
        head = 0
        while head < len(tr):
            s = q[head]; head += 1
            row = []
            for d in range(4):
                out = 0
                x = s
                while x:
                    b = x & -x; u = b.bit_length() - 1; x ^= b
                    y = mv[u][d]
                    out |= 1 << y
                if out not in sid:
                    sid[out] = len(tr); tr.append(None); q.append(out)
                row.append(sid[out])
            tr[sid[s]] = tuple(row)
            if s & sh_bit:
                goal_ids.append(sid[s])
        starts.append(sid[s0])
        goals.append(set(goal_ids))
        trans.append(tr)
        sub_index.append(len(tr))
    # BFS over product of subset automata
    radices = []
    m = 1
    for c in sub_index:
        radices.append(m)
        m *= c
    def pack(state):
        s = 0
        for i in range(k):
            s += radices[i] * state[i]
        return s
    start = tuple(starts)
    def is_goal(st):
        for i in range(k):
            if st[i] not in goals[i]:
                return False
        return True
    if is_goal(start):
        return 0
    seen = {pack(start)}
    frontier = [start]
    depth = 0
    while frontier:
        depth += 1
        nxt = []
        for st in frontier:
            for d in range(4):
                ns = tuple(trans[i][st[i]][d] for i in range(k))
                p = 0
                for i in range(k):
                    p += radices[i] * ns[i]
                if p in seen:
                    continue
                if is_goal(ns):
                    return depth
                seen.add(p)
                nxt.append(ns)
        frontier = nxt
    raise RuntimeError("unreachable")

def p2_region(grid):
    n, mv, robots, shelters, comp = parse(grid)
    counts = {}
    for r in robots:
        counts[comp[r]] = counts.get(comp[r], 0) + 1
    if all(c == 1 for c in counts.values()):
        return p2_subset_product(n, mv, robots, shelters)
    return p2_joint_tuple(n, mv, robots, shelters)

def p2_via_c(path):
    import subprocess
    exe = os.path.join(os.path.dirname(os.path.abspath(path)), "p2solve")
    if not os.path.exists(exe):
        exe = os.path.join(os.path.dirname(os.path.abspath(__file__)), "p2solve")
    r = subprocess.run([exe, path], capture_output=True, text=True)
    vals = [int(l) for l in r.stdout.split()]
    if len(vals) != len(regions_in):
        raise RuntimeError("p2solve failed: " + r.stderr[-500:])
    p = 1
    for v in vals:
        p *= v
    return p, vals

def main(path):
    global regions_in
    text = open(path).read()
    regions_in = list(regions(text))
    p1 = 1
    for g in regions_in:
        p1 *= p1_region(g)
    print(f"p1 {p1}", flush=True)
    p2, vals = p2_via_c(path)
    print(f"  regions: {vals}", file=sys.stderr, flush=True)
    print(f"p2 {p2}", flush=True)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "input.txt")
