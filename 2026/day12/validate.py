"""Validate compose(): compare D[1][room][a][b][offset] against direct BFS on the
room's depth-1 map (19x19 rooms of 19x19 cells)."""
import solve, heapq, sys
from collections import deque

INF = float("inf")
rooms, order = solve.parse(open("input.txt").read())
S = solve.sides if hasattr(solve, "sides") else solve.SIDES


def deploy(grid):
    out = []
    for row in grid:
        blocks = [[rooms[ch][0][t] for ch in row] for t in range(len(rooms[row[0][0]][0]))]
        out.extend("".join(b) for b in blocks)
    return out


def openings_at(side, full):
    H, W = len(full), len(full[0])
    res = []
    if side in (0, 2):
        r = 0 if side == 0 else H - 1
        for c in range(W):
            if full[r][c] == ".":
                res.append((r, c))
    else:
        c = 0 if side == 3 else W - 1
        for r in range(H):
            if full[r][c] == ".":
                res.append((r, c))
    return res


def bfs(full, src, tgt):
    H, W = len(full), len(full[0])
    if src == tgt:
        return 0
    w = [ord(ch) == 0x2E for row in full for ch in row]
    dist = {src: 0}
    dq = deque([src])
    tr, tc = tgt
    while dq:
        r, c = dq.popleft()
        d = dist[(r, c)]
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < H and 0 <= nc < W and w[nr * W + nc] and (nr, nc) not in dist:
                if (nr, nc) == tgt:
                    return d + 1
                dist[(nr, nc)] = d + 1
                dq.append((nr, nc))
    return INF


def main():
    D0 = {n: solve.base_matrix(g) for n, (g, _) in rooms.items()}
    bad = checked = 0
    for r in sys.argv[1:] or ["v", "m", "Q", "9"]:
        full = deploy(rooms[r][1])
        D1 = solve.compose(rooms[r][1], D0)
        op = {s: openings_at(s, full) for s in (0, 1, 2, 3)}
        # offset p corresponds to source opening index i, target index i+p
        for a, b in ((3, 1), (0, 2), (3, 3), (1, 1), (0, 1), (2, 3)):
            model = D1[a][b]
            for p, mc in model.items():
                i = -p if p < 0 else 0
                j = i + p
                if j >= len(op[a]) or j >= len(op[b]) or i >= len(op[a]):
                    continue
                t = bfs(full, op[a][i], op[b][j])
                checked += 1
                if t != mc:
                    print("MISMATCH", r, (a, b, p), "brute", t, "model", mc)
                    bad += 1
        print(r, "done", flush=True)
    print("checked", checked, "pairs, mismatches", bad)


main()
