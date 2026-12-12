#!/usr/bin/env python3
"""AoC 2026 day 12 - Unfathomable Workshop.

Every room type in the schematic has exactly ONE opening on each outer wall,
at the same (middle) row/column, so every deployment at every depth has one
opening per side and two adjacent tiles are reachable from each other only
through those aligned openings. A shortest left-to-right path never returns
to a column it has left, so the distance composes exactly:

  D[d][r][a][b] = fewest steps from the a-side opening of a depth-d
                  deployment of room r to its b-side opening.
  D[0]          = plain BFS inside the room's mundane grid.
  D[d>=1]       = Dijkstra over the room template's grid of depth-(d-1)
                  children: nodes are children's opening cells, moving inside
                  a child costs its D, stepping across a shared wall costs 1.

Answer: sum of D[k-1] W->E costs along the root's template row + 1 per
interior boundary (all crossings happen at the shared middle opening row).
"""
import heapq
import re
import sys

NORTH, EAST, SOUTH, WEST = 0, 1, 2, 3
SIDES = (NORTH, EAST, SOUTH, WEST)
OPP = {NORTH: SOUTH, SOUTH: NORTH, EAST: WEST, WEST: EAST}
DIRV = {NORTH: (-1, 0), SOUTH: (1, 0), EAST: (0, 1), WEST: (0, -1)}
INF = float("inf")


def parse(text):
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


def check_single_openings(rooms):
    for name, (grid, _) in rooms.items():
        for side in SIDES:
            assert len(openings(grid, side)) == 1, (name, side, openings(grid, side))


def base_matrix(grid):
    """D[0][r][a][b]: fewest steps between the room's own opening cells."""
    h, w = len(grid), len(grid[0])
    pos = {side: openings(grid, side)[0] for side in SIDES}
    cell = {NORTH: lambda i: (0, i), SOUTH: lambda i: (h - 1, i),
            EAST: lambda i: (i, w - 1), WEST: lambda i: (i, 0)}
    d = [[INF] * 4 for _ in SIDES]
    for a in SIDES:
        sr, sc = cell[a](pos[a])
        dist = {(sr, sc): 0}
        pq = [(0, sr, sc)]
        while pq:
            du, r, c = heapq.heappop(pq)
            if du > dist.get((r, c), INF):
                continue
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < h and 0 <= nc < w and grid[nr][nc] == ".":
                    if du + 1 < dist.get((nr, nc), INF):
                        dist[(nr, nc)] = du + 1
                        heapq.heappush(pq, (du + 1, nr, nc))
        for b in SIDES:
            d[a][b] = dist.get(cell[b](pos[b]), INF)
    return d


def compose(tmpl, prev):
    """D[d][r] for one room, from its template and D[d-1] of every child type.
    D[a][b] is the distance between two map cells: the child openings on the
    parent's a- and b-side boundaries."""
    n = len(tmpl)
    edges = {}

    def add(u, v, w):
        if w < INF:
            edges.setdefault(u, []).append((v, w))

    for i in range(n):
        for j in range(n):
            Dc = prev[tmpl[i][j]]
            for s in SIDES:
                u = ("c", i, j, s)
                for a in SIDES:
                    add(u, ("c", i, j, a), Dc[s][a])  # move inside this child
            for a in SIDES:
                dr, dc = DIRV[a]
                i2, j2 = i + dr, j + dc
                if 0 <= i2 < n and 0 <= j2 < n:
                    add(("c", i, j, a), ("c", i2, j2, OPP[a]), 1)  # one step across

    res = {}
    for src in SIDES:
        dist = {}
        pq = []
        for i in range(n):
            j = 0 if src == WEST else n - 1
            key = ("c", i, j, src)
            dist[key] = 0
            pq.append((0, key))
        heapq.heapify(pq)
        while pq:
            du, u = heapq.heappop(pq)
            if du > dist.get(u, INF):
                continue
            for v, w in edges.get(u, []):
                nd = du + w
                if nd < dist.get(v, INF):
                    dist[v] = nd
                    heapq.heappush(pq, (nd, v))
        row = []
        for tgt in SIDES:
            best = INF
            for i in range(n):
                j = 0 if tgt == WEST else n - 1
                d = dist.get(("c", i, j, tgt), INF)
                if d < best:
                    best = d
            row.append(best)
        res[src] = row
    return res


def row_cost(tmpl_row, D):
    """Left boundary -> right boundary across one template row of tiles."""
    cost = None
    for ch in tmpl_row:
        c = D[ch][WEST][EAST]
        if c >= INF:
            return INF
        cost = c if cost is None else cost + 1 + c
        if cost >= INF:
            return INF
    return INF if cost is None else cost


def solve(rooms, root, k):
    check_single_openings(rooms)
    D = {name: base_matrix(grid) for name, (grid, _) in rooms.items()}
    for _ in range(1, k):
        D = {name: compose(tmpl, D) for name, (_, tmpl) in rooms.items()}
    return row_cost(rooms[root][1][0], D)


def main():
    rooms, order = parse(open(sys.argv[1]).read())
    root = order[0]
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    print("p1", solve(rooms, root, k))


if __name__ == "__main__":
    main()
