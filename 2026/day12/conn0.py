"""T_0 connectivity profile of every real room: which side-pairs are internally
connected inside the mundane grid, plus costs. Aggregate pattern statistics."""
import model
from model import parse, openings, INF, SIDES, NORTH, EAST, SOUTH, WEST

NAME = {0: "N", 1: "E", 2: "S", 3: "W"}
SIDEIDX = {"N": 0, "E": 1, "S": 2, "W": 3}


def grid_costs(grid):
    h, w = len(grid), len(grid[0])
    pos = {s: openings(grid, s) for s in SIDES}
    assert all(len(v) == 1 for v in pos.values()), "one opening per side expected"
    cell = {NORTH: lambda i: (0, i), SOUTH: lambda i: (h - 1, i),
            EAST: lambda i: (i, w - 1), WEST: lambda i: (i, 0)}
    out = {}
    for a in SIDES:
        sr, sc = cell[a](pos[a][0])
        dist = [[-1] * w for _ in range(h)]
        dist[sr][sc] = 0
        frontier = [(sr, sc)]
        d = 0
        while frontier:
            d += 1
            nf = []
            for r, c in frontier:
                for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < h and 0 <= nc < w and grid[nr][nc] == "." and dist[nr][nc] == -1:
                        dist[nr][nc] = d
                        nf.append((nr, nc))
            frontier = nf
        for b in SIDES:
            tr, tc = cell[b](pos[b][0])
            out[(a, b)] = dist[tr][tc]  # -1 = unreachable
    return out


if __name__ == "__main__":
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    rooms, order = parse(open(path).read())
    from collections import Counter
    pats = Counter()
    for r in order:
        g = rooms[r][0]
        co = grid_costs(g)
        reach = set()
        for (a, b), v in co.items():
            if v >= 0:
                reach.add((a, b))
        s = "".join(NAME[a] + NAME[b] for a, b in sorted(reach))
        pats[s] += 1
        if r == order[0] or len(pats) <= 1:
            print(r, "reachable pairs:", sorted((NAME[a], NAME[b], v)
                  for (a, b), v in co.items() if v >= 0))
    print("distinct connectivity patterns:", len(pats))
    for p, c in pats.most_common():
        print(f"  {c:3d} rooms: {p}")
