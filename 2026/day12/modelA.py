"""Candidate model A: the "center graph" (4 side-nodes per tile, scalar per room).

Every crossing between two level-d tiles in this model happens at the *central*
port of the tiles. Exact at L=2 (all room-room crossings are room openings),
but it drops the other 19^(L-2) aligned crossings at higher levels, so it is an
upper bound on the answer from L=3 on unless those crossings are never useful.
"""
import heapq
import sys

import core

INF = 1 << 60
NORTH, EAST, SOUTH, WEST = 0, 1, 2, 3
SIDES = (NORTH, EAST, SOUTH, WEST)
OPP = (SOUTH, WEST, NORTH, EAST)
DIRV = {NORTH: (-1, 0), EAST: (0, 1), SOUTH: (1, 0), WEST: (0, -1)}


def base_matrix(grid):
    h, w = len(grid), len(grid[0])
    mid = w // 2
    assert all(grid[r][c] == "." for r, c in
               ((0, mid), (h - 1, mid), (mid, 0), (mid, w - 1))), grid
    cells = [(0, mid), (mid, w - 1), (h - 1, mid), (mid, 0)]
    D = [[INF] * 4 for _ in range(4)]
    for a, (sr, sc) in enumerate(cells):
        dist = [[-1] * w for _ in range(h)]
        dist[sr][sc] = 0
        front = [(sr, sc)]
        d = 0
        while front:
            d += 1
            nf = []
            for r, c in front:
                for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < h and 0 <= nc < w and grid[nr][nc] == "." and dist[nr][nc] < 0:
                        dist[nr][nc] = d
                        nf.append((nr, nc))
            front = nf
        for b, (tr, tc) in enumerate(cells):
            if dist[tr][tc] >= 0:
                D[a][b] = dist[tr][tc]
    return D


def compose(tmpl, tables):
    """4x4 center distances of a deployment whose children have `tables`."""
    n = len(tmpl)

    def nid(i, j, s):
        return (i * n + j) * 4 + s

    V = n * n * 4
    T = [[INF] * 4 for _ in range(4)]
    bnd = [[(0, k, 0) for k in range(n)], [(k, n - 1, 1) for k in range(n)],
           [(n - 1, k, 2) for k in range(n)], [(k, 0, 3) for k in range(n)]]
    for a in SIDES:
        dist = [INF] * V
        pq = []
        for (i, j, s) in bnd[a]:
            x = nid(i, j, s)
            dist[x] = 0
            pq.append((0, x))
        heapq.heapify(pq)
        while pq:
            d, x = heapq.heappop(pq)
            if d > dist[x]:
                continue
            s2 = x % 4
            cellid = x // 4
            i, j = divmod(cellid, n)
            row = tables[tmpl[i][j]][s2]
            for b in SIDES:
                y = nid(i, j, b)
                nd = d + row[b]
                if nd < dist[y]:
                    dist[y] = nd
                    heapq.heappush(pq, (nd, y))
            dr, dc = DIRV[s2]
            i2, j2 = i + dr, j + dc
            if 0 <= i2 < n and 0 <= j2 < n:
                y = nid(i2, j2, OPP[s2])
                if d + 1 < dist[y]:
                    dist[y] = d + 1
                    heapq.heappush(pq, (d + 1, y))
        for b in SIDES:
            T[a][b] = min(dist[nid(i, j, b)] for (i, j, _) in bnd[b])
    return T


def answer(rooms, root, L):
    D = {r: base_matrix(g) for r, (g, _) in rooms.items()}
    for _ in range(L - 1):
        D = {r: compose(t, D) for r, (_, t) in rooms.items()}
    return D[root][WEST][EAST]


if __name__ == "__main__":
    path, Ls = sys.argv[1], [int(x) for x in sys.argv[2:]]
    rooms, order = core.parse(open(path).read())
    for L in Ls:
        print(f"center-model L={L}: {answer(rooms, order[0], L)}", flush=True)
