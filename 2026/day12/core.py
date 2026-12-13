"""Day 12 core toolkit (rewrite).

Convention used everywhere here: LEVEL L means a fully-mundanized map of side
m^L where m = room grid side (5 for the example, 19 for the real input).
  L = 1  -> one mundane room (side m)
  L = 2  -> root's template deployed mundane (side m^2)  == puzzle "0 expansions"
  puzzle "k expansions" == L = k+2: example L=2 -> 40, L=3 -> 222, L=10 -> 19472200
  real p1: L=10 (side 19^10).

Provides: parsing, materialisation of the fully-deployed map, brute-force BFS.
"""
import re
from collections import deque

import numpy as np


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


def name_grid(rooms, root, L):
    """numpy uint8 grid of room names for a level-L deployment (side m^(L-1))."""
    tmpl = {name: np.array([[ord(c) for c in row] for row in tpl], dtype=np.uint8)
            for name, (_, tpl) in rooms.items()}
    g = np.array([[ord(root)]], dtype=np.uint8)
    for _ in range(L - 1):
        A, B = g.shape
        m = tmpl[root].shape[0]
        out = np.empty((A * m, B * m), dtype=np.uint8)
        for i in range(A):
            for j in range(B):
                out[i * m:(i + 1) * m, j * m:(j + 1) * m] = tmpl[chr(g[i, j])]
        g = out
    return g


def floor_map(rooms, L, names=None):
    """numpy uint8 map, 1 = floor, side m^L."""
    m = len(rooms[next(iter(rooms))][0])
    if names is None:
        root = next(iter(rooms))  # only correct when called with names for non-root
        raise ValueError("name grid must be supplied (root not known here)")
    tbl = np.zeros((256, m, m), dtype=np.uint8)
    for name, (grid, _) in rooms.items():
        tbl[ord(name)] = np.array([[1 if c == "." else 0 for c in row] for row in grid],
                                  dtype=np.uint8)
    A, B = names.shape
    out = np.empty((A * m, B * m), dtype=np.uint8)
    for i in range(A):                       # row-chunked: keeps peak memory low
        out[i * m:(i + 1) * m] = tbl[names[i]].transpose(1, 0, 2).reshape(m, B * m)
    return out


def bfs_answer(floor):
    """Fewest steps from any floor cell of column 0 to any of the last column.
    None if unreachable. Level-synchronous BFS over flat indices (no dist array)."""
    H, W = floor.shape
    open_cell = bytearray(floor.reshape(-1).tobytes())
    vis = bytearray(H * W)
    front = []
    for r in range(H):
        if open_cell[r * W]:
            vis[r * W] = 1
            front.append(r * W)
    last = W - 1
    if any(p % W == last for p in front):
        return 0
    d = 0
    N = H * W
    while front:
        d += 1
        nxt = []
        ap = nxt.append
        for p in front:
            c = p % W
            for q in ((p - W,) if p >= W else ()) + ((p + W,) if p + W < N else ()) \
                     + ((p - 1,) if c > 0 else ()) + ((p + 1,) if c < last else ()):
                if vis[q] or not open_cell[q]:
                    continue
                vis[q] = 1
                if q % W == last:
                    return d
                ap(q)
        front = nxt
    return None


def brute(rooms, root, L):
    names = name_grid(rooms, root, L)
    fl = floor_map(rooms, L, names)
    return bfs_answer(fl)


if __name__ == "__main__":
    import sys
    path = sys.argv[1]
    rooms, order = parse(open(path).read())
    for L in [int(x) for x in sys.argv[2:]] or [2]:
        print(f"L={L} side={len(rooms[order[0]][0]) ** L}", flush=True)
        print("  answer:", brute(rooms, order[0], L), flush=True)
