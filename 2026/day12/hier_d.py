"""Hierarchical port DISTANCE model with dead-port pruning (exact if sound).

Per (type, level): live ports of a level-d tile of that type = boundary ports
that can reach another boundary port of the same tile, plus the exact all-pairs
shortest-path distances between them, plus their connected components.
Composition: Dijkstra over the 19x19 grid of children, nodes = children's live
ports, intra-child edges from the child's distance table, crossing edges of cost
1 between equal-index ports on a shared wall.

Ports are encoded as side * BIG + index (index = position along the side, i.e.
the aligned row/col t with absolute coordinate 9 + 19*t relative to the tile).
"""
import heapq
import sys
from collections import defaultdict

import core
import exact
from hier import enc, dec, level1_classes, NORTH, EAST, SOUTH, WEST, SIDES, INF


def compose_dist(tmpl, child, K):
    """child: type -> (ports sorted list, dist dict[(p,q)]=d). Returns the same
    for the parent tile."""
    n = len(tmpl)
    # node ids for children's live ports
    nid = {}
    cellports = [[defaultdict(list) for _ in range(n)] for _ in range(n)]
    edges = defaultdict(list)
    for i in range(n):
        for j in range(n):
            t = tmpl[i][j]
            ports, dist = child[t]
            ids = []
            for p in ports:
                side, idx = dec(p)
                key = (i, j, p)
                if key not in nid:
                    nid[key] = len(nid)
                    cellports[i][j][side].append((idx, nid[key]))
                ids.append(nid[key])
            for a in range(len(ids)):
                for b in range(len(ids)):
                    if a != b:
                        w = dist.get((ports[a], ports[b]), INF)
                        if w < INF:
                            edges[ids[a]].append((ids[b], w))
    for i in range(n):
        for j in range(n):
            for (di, dj, sa, sb) in ((0, 1, EAST, WEST), (1, 0, SOUTH, NORTH)):
                i2, j2 = i + di, j + dj
                if not (0 <= i2 < n and 0 <= j2 < n):
                    continue
                A = dict(cellports[i][j][sa])
                B = dict(cellports[i2][j2][sb])
                for t in A.keys() & B.keys():
                    edges[A[t]].append((B[t], 1))
                    edges[B[t]].append((A[t], 1))

    # parent boundary ports
    bports = []
    for (i, j, p), u in nid.items():
        side, idx = dec(p)
        on_edge = ((side == NORTH and i == 0) or (side == SOUTH and i == n - 1)
                   or (side == WEST and j == 0) or (side == EAST and j == n - 1))
        if not on_edge:
            continue
        band = j if side in (NORTH, SOUTH) else i
        bports.append((enc(side, band * K + idx), u))
    seen = {}
    uniq = []
    for p, u in bports:
        if p not in seen:
            seen[p] = u
            uniq.append((p, u))
    bports = sorted(uniq)

    V = len(nid)
    res_ports, res_dist = [], {}
    for p, u in bports:
        dist = [INF] * V
        dist[u] = 0
        pq = [(0, u)]
        while pq:
            d, x = heapq.heappop(pq)
            if d > dist[x]:
                continue
            for y, w in edges.get(x, ()):
                if d + w < dist[y]:
                    dist[y] = d + w
                    heapq.heappush(pq, (d + w, y))
        row = []
        for p2, u2 in bports:
            if p2 != p and dist[u2] < INF:
                row.append((p2, dist[u2]))
        if row:
            res_ports.append(p)
            for p2, d in row:
                res_dist[(p, p2)] = d
    return res_ports, res_dist


def components(ports, dist):
    groups = defaultdict(list)
    par = {p: p for p in ports}

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    for (a, b) in dist:
        ra, rb = find(a), find(b)
        if ra != rb:
            par[rb] = ra
    for p in ports:
        groups[find(p)].append(p)
    return list(groups.values())


def build_tables(rooms, level=1):
    """Return the level-1 live-port tables for the given parsed rooms dict."""
    assert level == 1
    c1 = level1_classes(rooms)
    tbl = {}
    for r in rooms:
        ports = sorted({p for c in c1[r] for p in c})
        D = exact.d0(rooms[r][0])
        dist = {}
        for a in SIDES:
            for b in SIDES:
                if a != b and D[a][b] < INF:
                    dist[(enc(a, 0), enc(b, 0))] = D[a][b]
        tbl[r] = (ports, dist)
    return tbl


def build(path, maxlevel, quiet=False):
    rooms, order = core.parse(open(path).read())
    root = order[0]
    m = len(rooms[root][0])
    c1 = level1_classes(rooms)
    tbl = {}
    for r in rooms:
        ports = sorted({p for c in c1[r] for p in c})
        D = exact.d0(rooms[r][0])
        dist = {}
        for a in SIDES:
            for b in SIDES:
                if a != b and D[a][b] < INF:
                    dist[(enc(a, 0), enc(b, 0))] = D[a][b]
        tbl[r] = (ports, dist)
    for level in range(1, maxlevel + 1):
        if level >= 2:
            K = m ** (level - 2)
            tbl = {r: compose_dist(rooms[r][1], tbl, K) for r in rooms}
        sizes = sorted((len(c) for r in tbl for c in components(*tbl[r])), reverse=True)
        hits = [(dec(a)[1], dec(b)[1], d) for (a, b), d in tbl[root][1].items()
                if dec(a)[0] == WEST and dec(b)[0] == EAST]
        best = min((d for _, _, d in hits), default=INF)
        if not quiet:
            print(f"level {level}: live_ports total={sum(len(t[0]) for t in tbl.values())} "
              f"max/type={max(len(t[0]) for t in tbl.values())} largest_comp={sizes[:4]} | "
              f"top W-E distance = {best if best < INF else 'NO_PATH'} "
              f"(pairs={len(hits)})", flush=True)
    return tbl


if __name__ == "__main__":
    build(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 4)
