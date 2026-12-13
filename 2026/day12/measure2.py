"""T_1 feasibility structure on real rooms.

For each room: full T_1 via model.compose(T_0), then per (a,b):
 - count of finite pairs, locations (first few)
 - whether finite set is exactly {(9,9)} for a!=b (the H(1) claim)
 - whether same-side finite off-diagonal exists (H(1) claims only diag/cost0)
Also: translation invariance count T[i][j]==T[i+1][j+1] on finite pairs.
"""
import sys, time
import numpy as np
import model
from model import parse, base_matrix, compose, INF

which = sys.argv[1:] or None
rooms, order = parse(open("input.txt").read())
T0 = {r: base_matrix(g) for r, (g, _) in rooms.items()}
names = which if which else order
print(f"{len(names)} rooms to check")
bad_H = 0
for r in names:
    t0 = time.time()
    T = compose(rooms[r][1], T0)
    el = time.time() - t0
    m = T.shape[2]
    lines = [f"=== room {r} (compose {el:.1f}s) ==="]
    for a in range(4):
        for b in range(4):
            M = T[a][b]
            fin = np.argwhere(M < INF)
            if a == b:
                off = [(p, q) for p, q in fin.tolist() if p != q]
                lines.append(f"{a}->{b}: diag={sum(1 for p,q in fin.tolist() if p==q)} offdiag_finite={len(off)}")
                if off:
                    bad_H += 1
            else:
                if len(fin) <= 12:
                    lines.append(f"{a}->{b}: finite={len(fin)} at {fin.tolist()}")
                else:
                    lines.append(f"{a}->{b}: finite={len(fin)} FIRST={fin[:8].tolist()}")
                if len(fin) != 1 or fin[0].tolist() != [m // 2, m // 2]:
                    bad_H += 1
    print("\n".join(lines), flush=True)
print("H(1)-violating (a,b) blocks:", bad_H)
