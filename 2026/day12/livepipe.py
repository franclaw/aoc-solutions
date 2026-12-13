"""Exact live-set pipeline (reachability): growth of live openings per
room/level, and the map's W/E connectivity at every depth k=1..8.

Sound by the trapped-opening argument: a dead (no-finite-pair) opening cannot
be used by any path except as a pointless backtrack; feasibility inside a child
= same connected component of its live-opening graph; wall crossing at equal
absolute coordinates. Positions: live nodes stored as (side, coord-along-side)
in tile-local absolute coordinates — valid child-local coords at the next level.
"""
import sys
import model
from model import parse, base_matrix, INF, NORTH, EAST, SOUTH, WEST

N, E, S, W = NORTH, EAST, SOUTH, WEST
OPP = [S, W, N, E]
DIRV = {N: (-1, 0), E: (0, 1), S: (1, 0), W: (0, -1)}


class UF:
    def __init__(self):
        self.p = {}

    def find(self, x):
        p = self.p
        p.setdefault(x, x)
        root = x
        while p[root] != root:
            root = p[root]
        while p[x] != root:
            p[x], x = root, p[x]
        return root

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[rb] = ra


def base_state(rooms):
    """Level 0 = mundane room: live openings (coord = its index on the side)
    grouped by T_0-reachability."""
    state = {}
    for r, (g, _) in rooms.items():
        h, w = len(g), len(g[0])
        T0 = base_matrix(g)
        # actual opening indices on the grid
        import model as M
        pos = {a: M.openings(g, a)[0] for a in (N, E, S, W)}
        live = set()
        uf = UF()
        for a in (N, E, S, W):
            for b in (N, E, S, W):
                if T0[a][b][0][0] < INF and (a != b):
                    live.add(a)
                    live.add(b)
                    uf.union((a, pos[a]), (b, pos[b]))
        live = sorted((a, pos[a]) for a in live)
        comps = {(a, pos[a]): uf.find((a, pos[a])) for (a, _) in live}
        state[r] = (live, comps)
    return state


def compose_reach(tmpl, state, SZ):
    """One level up. S = side length of a child tile. Returns
    (live_nodes, comps) of the parent tile in parent-local coords."""
    m = len(tmpl)
    uf = UF()
    # enumerate all child live nodes in parent-absolute coords
    allnodes = []
    for i in range(m):
        for j in range(m):
            live, comps = state[tmpl[i][j]]
            R0, C0 = SZ * i, SZ * j
            for (a, c_local) in live:
                coord = C0 + c_local if a in (N, S) else R0 + c_local
                allnodes.append(((i, j), a, coord))
    keyset = set(allnodes)
    for n in allnodes:
        uf.find(n)
    # within-child unions: group by child component
    for i in range(m):
        for j in range(m):
            live, comps = state[tmpl[i][j]]
            R0, C0 = SZ * i, SZ * j
            groups = {}
            for (a, c_local) in live:
                coord = C0 + c_local if a in (N, S) else R0 + c_local
                groups.setdefault(comps[(a, c_local)], []).append(((i, j), a, coord))
            for g in groups.values():
                for n in g[1:]:
                    uf.union(g[0], n)
    # wall crossings: node ((i,j),a,coord) on child's a-wall; neighbor cell
    # (ni,nj) = (i+di, j+dj); its matching node has side OPP[a].
    # Wall line key: for N/W-side nodes the near edge coord; for S/E the far
    # edge normalized to the same value as the neighbor's near edge.
    def wall_key(a, coord, i, j):
        if a in (N, S):
            line = SZ * i + (SZ if a == S else 0)   # wall row
            return ("row", line, coord)             # + column along wall
        line = SZ * j + (SZ if a == E else 0)        # wall col
        return ("col", line, coord)                 # + row along wall
    by_key = {}
    for (cell, a, coord) in allnodes:
        i, j = cell
        di, dj = DIRV[a]
        ni, nj = i + di, j + dj
        if 0 <= ni < m and 0 <= nj < m:
            by_key.setdefault(wall_key(a, coord, i, j), []).append((cell, a, coord))
    for key, members in by_key.items():
        if len(members) < 2:
            continue
        # members on side a pair with members on side OPP[a]
        for x in members:
            _, ax, _ = x
            di, dj = DIRV[ax]
            ci, cj = x[0]
            ni, nj = ci + di, cj + dj
            y = ((ni, nj), OPP[ax], x[2])
            if y in keyset:
                uf.union(x, y)
    # parent boundary nodes and their component counts
    boundary = []
    for (cell, a, coord) in allnodes:
        i, j = cell
        if (a == N and i == 0) or (a == S and i == m - 1) or \
           (a == W and j == 0) or (a == E and j == m - 1):
            boundary.append(((cell, a, coord), a, coord))
    bcount = {}
    for nd, a, coord in boundary:
        bcount[uf.find(nd)] = bcount.get(uf.find(nd), 0) + 1
    live = []
    comps = {}
    for nd, a, coord in boundary:
        if bcount.get(uf.find(nd), 0) >= 2:
            live.append((a, coord))
            comps[(a, coord)] = uf.find(nd)
    return sorted(live), comps


def run(path, max_level=8, root=None):
    rooms, order = parse(open(path).read())
    if root is None:
        root = "T" if "T" in rooms else order[0]
    m = len(rooms[root][0])
    state = base_state(rooms)
    base_live = {r: len(state[r][0]) for r in rooms}
    print(f"level-0 (mundane) live openings: max={max(base_live.values())} "
          f"hist={sorted(base_live.values())}", flush=True)
    S = m
    results = {}
    for L in range(1, max_level + 1):
        state = {r: compose_reach(t, state, S) for r, (_, t) in rooms.items()}
        lc = {r: [sum(1 for (a, _) in state[r][0] if a == s) for s in (N, E, S, W)]
              for r in rooms}
        maxl = max(max(v) for v in lc.values())
        tot = sum(sum(v) for v in lc.values())
        lr, cmps = state[root]
        wcomps = {cmps[n] for n in lr if n[0] == W}
        ecomps = {cmps[n] for n in lr if n[0] == E}
        conn = "CONNECTED" if wcomps & ecomps else "disconnected"
        results[L] = (maxl, tot, conn)
        print(f"k={L}: max_live_side={maxl} total_live={tot} root {conn}", flush=True)
        if L <= 3:
            for r in list(rooms)[:3]:
                print(f"   {r}: N/E/S/W = {lc[r]}", flush=True)
        S *= m
        if maxl > 60000:
            print("live too large; stop", flush=True)
            break
    return results


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "input.txt")
