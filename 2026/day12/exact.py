"""EXACT model: shortest path on the room-port graph.

Key observation: every opening in the fully deployed map is an opening of some
mundane room, and every cell-level path decomposes into (a) intra-room walks
between that room's own openings and (b) unit steps through shared openings.
Replacing each intra-room walk by the room's shortest opening-to-opening path
is exact, so the answer = shortest path in the graph

    nodes: (room, side) for every room of the level-L room grid (19^(L-1) side)
    edges: (room,s) -> (room,s') cost D0[type][s][s']   (inside the room)
           (room,s) -> (neighbour,opp s) cost 1          (through the opening)

Sources: W ports of room-column 0. Targets: E ports of the last room column.
This is exact at every level; the cost is one node per room-port.
"""
import heapq
import sys

import core

INF = 1 << 60
NORTH, EAST, SOUTH, WEST = 0, 1, 2, 3
SIDES = (NORTH, EAST, SOUTH, WEST)
OPP = (SOUTH, WEST, NORTH, EAST)
DIRV = {NORTH: (-1, 0), EAST: (0, 1), SOUTH: (1, 0), WEST: (0, -1)}


def d0(grid):
    """D0[s][s'] shortest steps between a room's own openings; INF if none."""
    h, w = len(grid), len(grid[0])
    mid = w // 2
    cells = [(0, mid), (mid, w - 1), (h - 1, mid), (mid, 0)]
    assert all(grid[r][c] == "." for r, c in cells)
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


def room_graph_answer(rooms, names):
    """Dijkstra over the room-port graph of the room grid `names` (uint8 array)."""
    N = names.shape[0]
    D0 = {c: d0(g) for c, (g, _) in rooms.items()}

    def nid(r, c, s):
        return (r * N + c) * 4 + s

    dist = {}
    pq = []
    for r in range(N):
        x = nid(r, 0, WEST)
        dist[x] = 0
        pq.append((0, x))
    heapq.heapify(pq)
    while pq:
        d, x = heapq.heappop(pq)
        if d > dist.get(x, INF):
            continue
        s = x % 4
        room = x // 4
        r, c = divmod(room, N)
        if c == N - 1 and s == EAST:
            return d
        Dc = D0[chr(names[r, c])]
        for b in SIDES:
            w = Dc[s][b]
            if w >= INF:
                continue
            y = nid(r, c, b)
            nd = d + w
            if nd < dist.get(y, INF):
                dist[y] = nd
                heapq.heappush(pq, (nd, y))
        dr, dc = DIRV[s]
        r2, c2 = r + dr, c + dc
        if 0 <= r2 < N and 0 <= c2 < N:
            y = nid(r2, c2, OPP[s])
            if d + 1 < dist.get(y, INF):
                dist[y] = d + 1
                heapq.heappush(pq, (d + 1, y))
    return None


if __name__ == "__main__":
    path, Ls = sys.argv[1], [int(x) for x in sys.argv[2:]]
    rooms, order = core.parse(open(path).read())
    for L in Ls:
        names = core.name_grid(rooms, order[0], L)
        ans = room_graph_answer(rooms, names)
        print(f"room-graph L={L} side={names.shape[0]} rooms={names.size}: {ans}", flush=True)
