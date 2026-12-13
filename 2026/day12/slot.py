"""Exact slot-composition for AoC 2026 day 12.

Verified invariant (H(d)), checked at d=1 against direct BFS on deployed maps
for every room type of both the example and the real input:

  In T_d[r][a][b] (full boundary distance table of a depth-d deployment):
   - same-side pairs are finite only on the diagonal (i == j, cost 0);
   - different-side pairs are finite only at (c_d, c_d), the central opening
     of each side, c_d = (m^d - 1)/2 (all base-m digits == m//2).

Consequences (proved, see REPORT.md):
 - Non-central openings can never connect to anything: a path entering one can
   only wall-walk between the two children flanking that line and is stuck.
 - Distances between the surviving ("slot") openings close on themselves:
   representing each boundary by 4*m slot nodes (side, slot index) is exact at
   every depth. Composition = Dijkstra over the template grid of 4*m slot
   nodes per child, with through-child edges from the child's slot table and
   wall-crossing edges (cost 1) preserving the slot index.
 - The parent's slot p corresponds to child-row p, local slot m//2.

This module composes the 4m x 4m slot tables level by level, re-verifying
H(d) at each level, and outputs the map-crossing distance.
"""
import heapq
import numpy as np

import model

INF = 1 << 50
OPP = (2, 3, 0, 1)  # N,E,S,W -> S,W,N,E
_DIRV = {0: (-1, 0), 1: (0, 1), 2: (1, 0), 3: (0, -1)}


def level1_tables(rooms):
    """Full T_1 tables (all 19 openings per side == all slots at depth 1)."""
    T0 = {r: model.base_matrix(g) for r, (g, _) in rooms.items()}
    return {r: model.compose(t, T0) for r, (_, t) in rooms.items()}


def check_invariant(T, m, name=""):
    """H(d) on slot tables (which are full at d=1, trimmed after):
    same-side off-diagonal INF; cross-side finite only at (mid, mid)."""
    mid = m // 2
    bad = 0
    for r, Tt in T.items():
        for a in range(4):
            for b in range(4):
                M = Tt[a][b]
                if a == b:
                    mask = ~np.eye(m, dtype=bool)
                    bad += int(np.count_nonzero((M < INF) & mask))
                else:
                    for p in range(m):
                        for q in range(m):
                            if (p, q) != (mid, mid) and M[p][q] < INF:
                                bad += 1
                                if bad < 8:
                                    print(f"H-violation {name} room {r} {a}->{b} ({p},{q})", flush=True)
    return bad


def compose_slot(tmpl, tables, verify=False):
    """One recursion level on (4,m,m) slot tables. Parent slot p <-> child row
    p, local slot m//2 (that is where the parent's central lines of band p are)."""
    m = len(tmpl)
    ns = 4 * m
    n2 = m * m  # full parent indices the compose graph produces (p*m + q)

    def nid(i, j, s, p):
        return ((i * m + j) * 4 + s) * m + p

    flat = {}
    for r, t in tables.items():
        M = np.full((4 * m, 4 * m), INF, dtype=np.int64)
        for a in range(4):
            for b in range(4):
                M[a * m:(a + 1) * m, b * m:(b + 1) * m] = t[a][b]
        flat[r] = M
    V = m * m * ns
    T = np.full((4, 4, m, m), INF, dtype=np.int64)
    bnd = [[(k, 0, 3) for k in range(m)], [(k, m - 1, 1) for k in range(m)],
           [(0, k, 0) for k in range(m)], [(m - 1, k, 2) for k in range(m)]]
    for a in range(4):
        for p in range(m):
            i0, j0, s0 = bnd[a][p]
            src = nid(i0, j0, s0, m // 2)
            dist = np.full(V, INF, dtype=np.int64)
            dist[src] = 0
            pq = [(0, src)]
            while pq:
                d, x = heapq.heappop(pq)
                if d > dist[x]:
                    continue
                q2 = x % m
                s2 = (x // m) % 4
                cellid = x // ns
                i, j = divmod(cellid, m)
                base = cellid * ns
                cand = flat[tmpl[i][j]][s2 * m + q2] + d
                tgt = dist[base:base + ns]
                upd = np.nonzero(cand < tgt)[0]
                if upd.size:
                    dist[base + upd] = cand[upd]
                    for v in upd:
                        heapq.heappush(pq, (int(cand[v]), base + int(v)))
                dd, dc = _DIRV[s2]
                i2, j2 = i + dd, j + dc
                if 0 <= i2 < m and 0 <= j2 < m:
                    y = nid(i2, j2, OPP[s2], q2)
                    if d + 1 < dist[y]:
                        dist[y] = d + 1
                        heapq.heappush(pq, (d + 1, y))
            for b in range(4):
                for q in range(m):
                    i2, j2, s2 = bnd[b][q]
                    T[a][b][p][q] = dist[nid(i2, j2, s2, m // 2)]
    return T


def build(rooms, depth, m, progress=True):
    """Slot tables at each depth up to `depth`; returns dict depth -> tables."""
    out = {1: level1_tables(rooms)}
    bad = check_invariant(out[1], m, name="L1")
    print(f"depth 1: H-invariant violations: {bad}", flush=True)
    for d in range(2, depth + 1):
        out[d] = {r: compose_slot(t, out[d - 1]) for r, (_, t) in rooms.items()}
        bad = check_invariant(out[d], m, name=f"L{d}")
        print(f"depth {d}: H-invariant violations: {bad}", flush=True)
    return out


def answer(Td, root, m):
    """Leftmost->rightmost distance for the full depth-d map = min over slot
    pairs of the root's W->E table (non-slot openings provably dead)."""
    return int(Td[root][3][1].min())
