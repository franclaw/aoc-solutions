"""Exact live-pruned DISTANCE pipeline for AoC 2026 day 12.

state[room] at level L = (nodes, D):
  nodes: sorted list of LIVE boundary openings (side, coord-along-side) in
         tile-local absolute coords; live = has a finite pair to another.
  D: dense |nodes|x|nodes| int64 distances (INF across components).

Composition L-1 -> L for a room template: graph over all children's live
openings; within-child edges from the child's D; wall-crossing edges (cost 1)
between adjacent children at equal absolute coordinates. Dijkstra from every
boundary-position node; parent live = those with a finite pair; new table =
distances restricted to them. Exact by the trapped-opening argument: every
path between boundary openings only uses live openings of visited children.

Answer at level k = min D_root[W-node][E-node] (left column -> right column).
"""
import sys
import heapq
import numpy as np
import model
from model import parse, base_matrix, INF, NORTH, EAST, SOUTH, WEST
from livepipe import N, E, S, W, DIRV, OPP

INFv = np.int64(1) << 50


def base_state(rooms):
    """mundane rooms: live openings + distances (T_0)."""
    state = {}
    for r, (g, _) in rooms.items():
        T0 = base_matrix(g)
        pos = {a: model.openings(g, a)[0] for a in (N, E, S, W)}
        nodes = []
        for a in (N, E, S, W):
            for b in (N, E, S, W):
                if a != b and T0[a][b][0][0] < INF:
                    if (a, pos[a]) not in nodes:
                        nodes.append((a, pos[a]))
        nodes = sorted(nodes)
        n = len(nodes)
        D = np.full((n, n), INFv, dtype=np.int64)
        for x in range(n):
            for y in range(n):
                if x == y:
                    D[x][y] = 0
                else:
                    a, _ = nodes[x]; b, _ = nodes[y]
                    D[x][y] = T0[a][b][0][0] if T0[a][b][0][0] < INF else INFv
        state[r] = (nodes, D)
    return state


def compose(tmpl, state, SZ):
    """One level up for one room template. Returns (nodes, D) for the parent."""
    m = len(tmpl)
    # node enumeration: node id = flat index; also mapping per cell
    ids = {}          # node id -> (cell, side, coord_abs)
    cellnodes = {}    # cell -> list of (local pos, nid)
    nid = 0
    for i in range(m):
        for j in range(m):
            nodes, _D = state[tmpl[i][j]]
            R0, C0 = SZ * i, SZ * j
            lst = []
            for (a, cl) in nodes:
                coord = C0 + cl if a in (N, S) else R0 + cl
                ids[nid] = ((i, j), a, coord)
                lst.append(((a, cl), nid))
                nid += 1
            cellnodes[(i, j)] = lst
    V = nid

    # adjacency: within-child from child D; wall-cross cost 1
    adj = [[] for _ in range(V)]
    for i in range(m):
        for j in range(m):
            nodes, D = state[tmpl[i][j]]
            lst = cellnodes[(i, j)]
            k = len(lst)
            for xi in range(k):
                nx = lst[xi][1]
                for yi in range(k):
                    if xi == yi:
                        continue
                    w = int(D[nodes.index(lst[xi][0]), nodes.index(lst[yi][0])]) if False else int(D[xi][yi])
                    if w < INFv:
                        adj[nx].append((lst[yi][1], w))
    # wall crossings
    pos_index = {}  # (cell, side, coord) -> nid
    for k, ((cell, a, coord)) in ids.items():
        pos_index[(cell, a, coord)] = k
    for k in range(V):
        (i, j), a, coord = ids[k]
        di, dj = DIRV[a]
        ni, nj = i + di, j + dj
        if 0 <= ni < m and 0 <= nj < m:
            y = pos_index.get(((ni, nj), OPP[a], coord))
            if y is not None:
                adj[k].append((y, 1))

    # boundary nodes (parent side)
    boundary = []
    for k in range(V):
        (i, j), a, coord = ids[k]
        if (a == N and i == 0) or (a == S and i == m - 1) or \
           (a == W and j == 0) or (a == E and j == m - 1):
            boundary.append((k, a, coord))

    # Dijkstra from each boundary node
    rows = {}
    for (src, a, coord) in boundary:
        dist = np.full(V, INFv, dtype=np.int64)
        dist[src] = 0
        pq = [(0, src)]
        while pq:
            d, x = heapq.heappop(pq)
            if d > dist[x]:
                continue
            for (y, w) in adj[x]:
                nd = d + w
                if nd < dist[y]:
                    dist[y] = nd
                    heapq.heappush(pq, (nd, y))
        rows[src] = dist

    # live = boundary nodes with a finite pair to another boundary node
    live_srcs = []
    for (src, a, coord) in boundary:
        row = rows[src]
        if any(row[y] < INFv for (y, a2, c2) in boundary if y != src):
            live_srcs.append((src, a, coord))
    # new node set: parent boundary live, remapped to (side, coord)
    new_nodes = sorted((a, coord) for (_src, a, coord) in live_srcs)
    n = len(new_nodes)
    D = np.full((n, n), INFv, dtype=np.int64)
    key2idx = {(a, coord): x for x, (a, coord) in enumerate(new_nodes)}
    for (src, a, coord) in live_srcs:
        x = key2idx[(a, coord)]
        row = rows[src]
        for (y, a2, coord2) in boundary:
            y2 = key2idx.get((a2, coord2))
            if y2 is not None:
                D[x][y2] = row[y]
    return new_nodes, D


def run(path, levels=8, check=None, root=None):
    rooms, order = parse(open(path).read())
    if root is None:
        root = "T" if "T" in rooms else order[0]
    m = len(rooms[root][0])
    state = base_state(rooms)
    SZ = m
    print(f"{path}: rooms={len(rooms)} root={root} m={m}", flush=True)
    for L in range(1, levels + 1):
        state = {r: compose(t, state, SZ) for r, (_, t) in rooms.items()}
        nodes, D = state[root]
        wi = [x for x, (a, c) in enumerate(nodes) if a == W]
        ei = [x for x, (a, c) in enumerate(nodes) if a == E]
        ans = None
        if wi and ei:
            v = D[np.ix_(wi, ei)].min()
            if v < INFv:
                ans = int(v)
        maxl = max(sum(1 for (a, c) in state[r][0] if a == s)
                   for r in rooms for s in (N, E, S, W))
        print(f"k={L}: max_live_side={maxl} root_answer={ans}", flush=True)
        if check and L in check:
            want = check[L]
            got = ans
            print(f"   CHECK k={L}: expected {want} got {got} -> {'OK' if got == want else 'MISMATCH'}", flush=True)
        SZ *= m


if __name__ == "__main__":
    path = sys.argv[1]
    levels = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    if path == "example_1.txt":
        check = {1: 40, 2: 222, 3: 1168, 4: 6006, 8: 19472200}
    else:
        check = {1: None, 2: None}
    run(path, levels, check)
