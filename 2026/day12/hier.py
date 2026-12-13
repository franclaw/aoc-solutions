"""Hierarchical port CONNECTIVITY with dead-port pruning (exact).

Port model (proved equivalent to the cell-level problem, see exact.py):
  A level-d tile has 19^(d-1) openings per side, all of them openings of some
  room, at rows/cols 9 + 19*t relative to the tile. Crossing between two
  adjacent tiles at an aligned index t always exists (every room type has one
  opening per wall, always at its centre, so every tile has openings at every
  aligned index, independent of type).

  LIVE port = a boundary port of the tile that can reach ANOTHER boundary port
  of the same tile (through the tile's interior). Dead ports are unusable by any
  path: entering a child tile at a dead port means being unable to leave it at
  any other port. So per type and level we only propagate the partition of live
  ports into connected components -- this is an exact, compact summary, provided
  the live sets stay small. (Measured: see hier.log.)

Index convention: a level-(d+1) parent port index I on a side = p * K + idx,
where p = index of the boundary child along that side and idx is that child's
own port index (K = 19^(d-1) = ports per side of a level-d child).
"""
import sys
from collections import defaultdict

import core
import exact

INF = exact.INF
NORTH, EAST, SOUTH, WEST = 0, 1, 2, 3
SIDES = (NORTH, EAST, SOUTH, WEST)
SIDECH = "NESW"
BIG = 1 << 48


def enc(side, idx):
    return side * BIG + idx


def dec(p):
    return divmod(p, BIG)


class DSU:
    def __init__(self):
        self.par = {}

    def find(self, x):
        par = self.par
        root = x
        while par.get(root, root) != root:
            root = par[root]
        while par.get(x, x) != x:
            par[x], x = root, par[x]
        return root

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.par[rb] = ra


def level1_classes(rooms):
    """Per type: list of components (each a list of encoded ports) among the
    room's own four openings."""
    out = {}
    for name, (grid, _) in rooms.items():
        D = exact.d0(grid)
        ports = [enc(s, 0) for s in SIDES]
        dsu = DSU()
        for a in SIDES:
            for b in SIDES:
                if a != b and D[a][b] < INF:
                    dsu.union(ports[a], ports[b])
        groups = defaultdict(list)
        for p in ports:
            groups[dsu.find(p)].append(p)
        out[name] = [g for g in groups.values() if len(g) >= 2]
    return out


def compose_conn(tmpl, child_classes, K):
    """One level up. child_classes maps type -> components of level-(level) tiles
    with K ports per side. Returns components of the parent tile (port indices
    in the parent's own index space)."""
    n = len(tmpl)
    dsu = DSU()
    node = {}
    # per cell: side -> {child port index -> node id}
    cellports = [[defaultdict(dict) for _ in range(n)] for _ in range(n)]
    for i in range(n):
        for j in range(n):
            t = tmpl[i][j]
            for comp in child_classes[t]:
                ids = []
                for p in comp:
                    side, idx = dec(p)
                    key = (i, j, p)
                    if key not in node:
                        node[key] = len(node)
                        cellports[i][j][side][idx] = node[key]
                    ids.append(node[key])
                for x in ids[1:]:
                    dsu.union(ids[0], x)

    # crossings across shared child walls, at equal aligned index
    for i in range(n):
        for j in range(n):
            for (di, dj, sa, sb) in ((0, 1, EAST, WEST), (1, 0, SOUTH, NORTH)):
                i2, j2 = i + di, j + dj
                if not (0 <= i2 < n and 0 <= j2 < n):
                    continue
                A = cellports[i][j][sa]
                B = cellports[i2][j2][sb]
                for t in A.keys() & B.keys():
                    dsu.union(A[t], B[t])

    # parent boundary ports
    groups = defaultdict(list)
    for (i, j, p), nidv in node.items():
        side, idx = dec(p)
        on_edge = ((side == NORTH and i == 0) or (side == SOUTH and i == n - 1)
                   or (side == WEST and j == 0) or (side == EAST and j == n - 1))
        if not on_edge:
            continue
        band = j if side in (NORTH, SOUTH) else i
        groups[dsu.find(nidv)].append(enc(side, band * K + idx))
    return [sorted(set(g)) for g in groups.values() if len(set(g)) >= 2]


def run(path, maxlevel):
    rooms, order = core.parse(open(path).read())
    root = order[0]
    m = len(rooms[root][0])
    classes = level1_classes(rooms)
    for level in range(1, maxlevel + 1):
        if level >= 2:
            K = m ** (level - 2)
            classes = {r: compose_conn(rooms[r][1], classes, K) for r in rooms}
        allc = [c for cl in classes.values() for c in cl]
        sizes = sorted((len(c) for c in allc), reverse=True)
        per_type = {r: sum(len(c) for c in cl) for r, cl in classes.items()}
        hit = [len(c) for c in classes[root]
               if {dec(p)[0] for p in c} >= {WEST, EAST}]
        print(f"level {level}: live_ports: total={sum(per_type.values())} "
              f"max_per_type={max(per_type.values())} largest_comps={sizes[:6]} "
              f"| top map W-E connected: {bool(hit)} {('sizes ' + str(hit[:4])) if hit else ''}",
              flush=True)
    return classes


if __name__ == "__main__":
    path = sys.argv[1]
    run(path, int(sys.argv[2]) if len(sys.argv) > 2 else 6)


def check_level2(path):
    """Validate compose_conn at level 2 against a direct union-find over the
    room grid of each type's level-2 tile."""
    rooms, _ = core.parse(open(path).read())
    c1 = level1_classes(rooms)
    d0 = {r: exact.d0(g) for r, (g, _) in rooms.items()}
    bad = 0
    for r, (_, tmpl) in rooms.items():
        n = len(tmpl)
        m = len(rooms[r][0])
        # direct: nodes = (room, side) for every room of the n x n grid
        dsu = DSU()
        for i in range(n):
            for j in range(n):
                t = tmpl[i][j]
                for a in SIDES:
                    for b in SIDES:
                        if a != b and d0[t][a][b] < INF:
                            dsu.union((i, j, a), (i, j, b))
                for s in SIDES:
                    di, dj = exact.DIRV[s]
                    i2, j2 = i + di, j + dj
                    if 0 <= i2 < n and 0 <= j2 < n:
                        dsu.union((i, j, s), (i2, j2, exact.OPP[s]))
        groups = defaultdict(list)
        for i in range(n):
            for j in range(n):
                for s in SIDES:
                    on_edge = ((s == NORTH and i == 0) or (s == SOUTH and i == n - 1)
                               or (s == WEST and j == 0) or (s == EAST and j == n - 1))
                    if on_edge:
                        band = j if s in (NORTH, SOUTH) else i
                        groups[dsu.find((i, j, s))].append(enc(s, band))
        direct = sorted(sorted(set(g)) for g in groups.values() if len(set(g)) >= 2)
        got = sorted(sorted(c) for c in compose_conn(tmpl, c1, 1))
        if direct != got:
            bad += 1
            print(f"MISMATCH room {r}\n direct={direct}\n got   ={got}")
    print("level-2 check mismatches:", bad)
