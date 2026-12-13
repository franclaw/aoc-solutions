"""Exact compositional model for AoC 2026 day 12.

T[r] is a numpy (4,4,n,n) int64 table: T[a][b][i][j] = fewest steps between
the i-th opening on side a and the j-th opening on side b of a depth-d
deployment of room r, openings ordered along the side. n = m^d, m = room side.

Indexing convention (holds by induction, verified on deployed maps):
  a depth-d tile spanning absolute rows/cols [R0, R0 + m^(d+1)) has openings
  on every side at absolute coordinates == R0 + c (mod m), where c = m//2 is
  the opening index inside a mundane room; index = (coord-R0-c)/m.
  So the i-th W opening and the i-th E opening share the same absolute row,
  and crossing between aligned children preserves the local index.

compose() runs Dijkstra over the graph of children's boundary openings:
  nodes: (cell_i, cell_j, side s, local index u)
  edges: inside a child (cost T_{d-1}[child][s][s'][u][v]) and
         across a shared child wall (cost 1, index-preserving).
"""
import heapq
import numpy as np

NORTH, EAST, SOUTH, WEST = 0, 1, 2, 3
SIDES = (NORTH, EAST, SOUTH, WEST)
OPP = (SOUTH, WEST, NORTH, EAST)
_DIRV = {NORTH: (-1, 0), EAST: (0, 1), SOUTH: (1, 0), WEST: (0, -1)}
INF = 1 << 50


def parse(text):
    """Same parser as the original solve.py."""
    import re
    rooms, order, cur = {}, [], None
    for raw in text.splitlines():
        m = re.match(r'^Room "(.+)":$', raw)
        if m:
            cur = m.group(1)
            rooms[cur] = []
            order.append(cur)
            continue
        if cur is None:
            continue
        rooms[cur].append(raw)
    parsed = {}
    for name, lines in rooms.items():
        blocks, blk = [], []
        for ln in lines:
            if ln == "":
                if blk:
                    blocks.append(blk)
                    blk = []
                continue
            blk.append(ln)
        if blk:
            blocks.append(blk)
        walls = [b for b in blocks if all(set(l) <= set("#.") for l in b)]
        names = [b for b in blocks if b not in walls]
        assert len(walls) == 1 and len(names) == 1, (name, [len(b) for b in blocks])
        parsed[name] = (walls[0], names[0])
    return parsed, order


def openings(grid, side):
    h, w = len(grid), len(grid[0])
    n = w if side in (NORTH, SOUTH) else h
    out = []
    for idx in range(n):
        r, c = {NORTH: (0, idx), SOUTH: (h - 1, idx),
                EAST: (idx, w - 1), WEST: (idx, 0)}[side]
        if grid[r][c] == ".":
            out.append(idx)
    return out


def base_matrix(grid):
    """T_0: (4,4,1,1) distances between the room's own four opening cells."""
    h, w = len(grid), len(grid[0])
    pos = {s: openings(grid, s)[0] for s in SIDES}
    cell = {NORTH: lambda i: (0, i), SOUTH: lambda i: (h - 1, i),
            EAST: lambda i: (i, w - 1), WEST: lambda i: (i, 0)}
    T = np.full((4, 4, 1, 1), INF, dtype=np.int64)
    for a in SIDES:
        sr, sc = cell[a](pos[a])
        src = sr * w + sc
        dist = {src: 0}
        frontier = [src]
        d = 0
        while frontier:
            d += 1
            nf = []
            for p in frontier:
                r, c = divmod(p, w)
                for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nr, nc = r + dr, c + dc
                    q = nr * w + nc
                    if 0 <= nr < h and 0 <= nc < w and grid[nr][nc] == "." and q not in dist:
                        dist[q] = d
                        nf.append(q)
            frontier = nf
        for b in SIDES:
            tr, tc = cell[b](pos[b])
            T[a][b][0][0] = dist.get(tr * w + tc, INF)
    return T


def _boundary_nodes(m, n):
    """For each parent side: (i, j, s) descriptors of child cells on that side,
    ordered along the side, each repeated for its n local openings."""
    res = []
    for a in SIDES:
        lst = []
        for k in range(m):
            if a == WEST:
                lst.append((k, 0, WEST))
            elif a == EAST:
                lst.append((k, m - 1, EAST))
            elif a == NORTH:
                lst.append((0, k, NORTH))
            else:
                lst.append((m - 1, k, SOUTH))
        res.append(lst)
    return res


def compose(tmpl, tables, progress=None, src_sides=SIDES):
    """Full (4,4,mn,mn) table for one room at depth d+1 from depth-d tables.
    src_sides: limit which parent-side source rows are computed (others stay INF)."""
    m = len(tmpl)
    n = next(iter(tables.values())).shape[2]
    ns = 4 * n  # nodes per child
    n2 = m * n  # openings per side of the parent

    def nid(i, j, s, u):
        return ((i * m + j) * 4 + s) * n + u

    flat = {r: t.transpose(0, 2, 1, 3).reshape(ns, ns) for r, t in tables.items()}
    V = m * m * ns
    T = np.full((4, 4, n2, n2), INF, dtype=np.int64)
    bnodes = _boundary_nodes(m, n)

    for a in src_sides:
        for u in range(n2):
            i0, j0, s0 = bnodes[a][u // n]
            src = nid(i0, j0, s0, u % n)
            dist = np.full(V, INF, dtype=np.int64)
            dist[src] = 0
            pq = [(0, src)]
            while pq:
                d, x = heapq.heappop(pq)
                if d > dist[x]:
                    continue
                u2 = x % n
                s2 = (x // n) % 4
                cellid = x // ns
                i, j = divmod(cellid, m)
                base = cellid * ns
                row = flat[tmpl[i][j]][s2 * n + u2]
                cand = row + d
                tgt = dist[base:base + ns]
                upd = np.nonzero(cand < tgt)[0]
                if upd.size:
                    dist[base + upd] = cand[upd]
                    for v in upd:
                        heapq.heappush(pq, (int(cand[v]), base + int(v)))
                dd, dc = _DIRV[s2]
                i2, j2 = i + dd, j + dc
                if 0 <= i2 < m and 0 <= j2 < m:
                    y = nid(i2, j2, OPP[s2], u2)
                    if d + 1 < dist[y]:
                        dist[y] = d + 1
                        heapq.heappush(pq, (d + 1, y))
            for b in SIDES:
                for vidx in range(n2):
                    i2, j2, s2 = bnodes[b][vidx // n]
                    T[a][b][u][vidx] = dist[nid(i2, j2, s2, vidx % n)]
            if progress:
                progress(a, u)
    return T


def row_dp(tables, cols):
    """Exact x-monotone row DP over a row of depth-d tiles `cols` (room names).
    dp[i] = min cost from left edge to the i-th opening of the current left
    boundary, including all +1 tile-boundary crossings paid so far."""
    dp = np.zeros(next(iter(tables.values())).shape[2], dtype=np.int64)
    for ch in cols:
        M = tables[ch][WEST][:, EAST]  # (n,n)
        dp = (dp[:, None] + M).min(axis=0) + 1
    return int(dp.min())
