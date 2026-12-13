"""H(1) base-case verification, exact aggregate across all rooms.
Reports: same-side offdiag finite count; cross-side finite NOT at (9,9);
and the full center-pair survival pattern per room (which side pairs connect)."""
import numpy as np
import model
from model import parse, base_matrix, compose, INF

rooms, order = parse(open("input.txt").read())
T0 = {r: base_matrix(g) for r, (g, _) in rooms.items()}
NAME = {0: "N", 1: "E", 2: "S", 3: "W"}
off_bad = 0
same_bad = 0
pat = {}
for r in order:
    T = compose(rooms[r][1], T0)
    m = T.shape[2]
    mid = m // 2
    for a in range(4):
        for b in range(4):
            M = T[a][b]
            fin = M < INF
            if a == b:
                off = fin.copy()
                np.fill_diagonal(off, False)
                same_bad += int(off.sum())
            else:
                fin[mid, mid] = False
                off_bad += int(fin.sum())
    conns = "".join(NAME[a] + NAME[b] for a in range(4) for b in range(4)
                    if a != b and T[a][b][mid][mid] < INF)
    pat[conns] = pat.get(conns, 0) + 1
    print(r, "center conns:", conns or "(none)")
print("cross-side finite outside center pair:", off_bad)
print("same-side offdiag finite:", same_bad)
from collections import Counter
print("depth-1 center connection patterns:", Counter(pat.values()).most_common())
for k, v in Counter(pat).most_common():
    print(f"  {v:2d}: {k}")
