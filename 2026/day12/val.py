"""Exact validation: example k=1 -> 40, example k=2 -> 222, real k=2 -> inf.

Answer(k) = min_{i,j} T_k[root][WEST][EAST][i][j] where T_k is the exact
distance table of the fully deployed map (a depth-k deployment of root).
Also cross-checks T_1 tables of a room against direct BFS on its deployed
m*m x m*m map (boundary openings as sources)."""
import sys
import heapq
import numpy as np

import model
from model import parse, base_matrix, compose, INF, SIDES, NORTH, EAST, SOUTH, WEST


def build_tables(rooms, up_to):
    T = {r: base_matrix(g) for r, (g, _) in rooms.items()}
    for d in range(1, up_to + 1):
        T = {r: compose(t, T) for r, (_, t) in rooms.items()}
    return T


def answer(rooms, T, root):
    """min over all pairs = full-map left->right distance (no row restriction);
    mid = the parent-SPEC's middle-row-band entry T[W][E][mid][mid]."""
    M = T[root][WEST][EAST]
    n = M.shape[0]
    mid = (n - 1) // 2
    return int(M.min()), int(M[mid][mid])


def brute(rooms, root, k):
    """Deploy root to depth k explicitly, BFS from left column to right column."""
    def expand(g):
        out = []
        for row in g:
            blocks = [rooms[ch][1] for ch in row]
            for t in range(len(blocks[0])):
                out.append("".join(b[t] for b in blocks))
        return out
    g = rooms[root][1]
    for _ in range(k - 1):
        g = expand(g)
    out = []
    for row in g:
        blocks = [[rooms[ch][0][t] for ch in row] for t in range(len(rooms[row[0][0]][0]))]
        out.extend("".join(b) for b in blocks)
    full = out
    h, w = len(full), len(full[0])
    dist = {}
    pq = []
    for r in range(h):
        if full[r][0] == ".":
            dist[(r, 0)] = 0
            pq.append((0, r, 0))
    heapq.heapify(pq)
    while pq:
        du, r, c = heapq.heappop(pq)
        if du > dist.get((r, c), INF):
            continue
        if c == w - 1:
            return du
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < h and 0 <= nc < w and full[nr][nc] == "." and du + 1 < dist.get((nr, nc), INF):
                dist[(nr, nc)] = du + 1
                heapq.heappush(pq, (du + 1, nr, nc))
    return INF


def check_T1_vs_bfs(rooms, which):
    """For chosen rooms: compare T_1 full table against BFS on the deployed map."""
    T0 = {r: base_matrix(g) for r, (g, _) in rooms.items()}
    m = len(rooms[next(iter(rooms))][0])
    for r in which:
        tmpl = rooms[r][1]
        out = []
        for row in tmpl:
            blocks = [[rooms[ch][0][t] for ch in row] for t in range(m)]
            out.extend("".join(b) for b in blocks)
        full = out
        h, w = len(full), len(full[0])
        op = {s: [] for s in SIDES}
        for s in SIDES:
            for idx in range(w if s in (NORTH, SOUTH) else h):
                rr, cc = {NORTH: (0, idx), SOUTH: (h - 1, idx),
                          EAST: (idx, w - 1), WEST: (idx, 0)}[s]
                if full[rr][cc] == ".":
                    op[s].append(rr * w + cc)
        T1 = compose(tmpl, T0)
        bad = 0
        for a in SIDES:
            for src in op[a]:
                dist = {src: 0}
                frontier = [src]
                d = 0
                while frontier:
                    d += 1
                    nf = []
                    for p in frontier:
                        rr, cc = divmod(p, w)
                        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            nr, nc = rr + dr, cc + dc
                            q = nr * w + nc
                            if 0 <= nr < h and 0 <= nc < w and full[nr][nc] == "." and q not in dist:
                                dist[q] = d
                                nf.append(q)
                    frontier = nf
                ia = op[a].index(src)
                for b in SIDES:
                    for jb, tgt in enumerate(op[b]):
                        got = dist.get(tgt, INF)
                        want = int(T1[a][b][ia][jb])
                        if got != want:
                            bad += 1
                            print("MISMATCH", r, a, ia, b, jb, "bfs", got, "model", want)
        print(f"T1 check room {r}: openings {len(op[WEST])} per side, mismatches {bad}", flush=True)


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "ex":
        rooms, order = parse(open("example_1.txt").read())
        root = order[0]
        for k in (1, 2):
            T = build_tables(rooms, k)
            print(f"example k={k} model: {answer(rooms, T, root)}", flush=True)
        for k in (1, 2):
            print(f"example k={k} brute: {brute(rooms, root, k)}", flush=True)
        check_T1_vs_bfs(rooms, [root, order[1]])
    elif what == "real":
        rooms, order = parse(open("input.txt").read())
        root = order[0]
        T = build_tables(rooms, 2)
        print("real k=2 model:", answer(rooms, T, root), flush=True)
        print("real k=2 brute:", brute(rooms, root, 2), flush=True)
        check_T1_vs_bfs(rooms, [root])
    elif what == "ex8":
        rooms, order = parse(open("example_1.txt").read())
        root = order[0]
        for k in (3, 4, 5):
            T = build_tables(rooms, k)
            print(f"example k={k} model: {answer(rooms, T, root)}", flush=True)
