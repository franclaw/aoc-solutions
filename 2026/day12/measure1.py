"""Measure the structure of T_1 tables on real rooms (n = m openings/side).

Questions:
  - translation invariance: T[a][b][i][j] == T[a][b][i+1][j+1]?
  - far-offset constancy: T[a][b][i][j] constant for |i-j| >= k0?
  - separability: T[i][j] == R[i] + C[j] (far from diagonal)?
  - Monge-ness: T[i][j] + T[i'][j'] <= T[i][j'] + T[i'][j] for i<i', j<j'?
  - min-pair location: where do the best W->E crossings sit?
"""
import numpy as np
import model

rooms, order = model.parse(open("input.txt").read())
T0 = {r: model.base_matrix(g) for r, (g, _) in rooms.items()}
T1 = {r: model.compose(t, T0) for r, (_, t) in rooms.items()}
INF = 1 << 50
names = list(rooms)
print(f"{len(names)} rooms, n={T1[names[0]].shape[2]}")

tot = {"trans_ok": 0, "trans_bad": 0, "sep_ok": 0, "sep_bad": 0,
       "monge_ok": 0, "monge_bad": 0}
for r in names:
    T = T1[r]
    m = T.shape[2]
    lines = []
    for a in range(4):
        for b in range(4):
            M = T[a][b]
            fin = M < INF
            # translation invariance
            ti = M[:-1, :-1]
            tj = M[1:, 1:]
            both = (ti < INF) & (tj < INF)
            tot["trans_ok"] += int((ti[both] == tj[both]).sum())
            tot["trans_bad"] += int((ti[both] != tj[both]).sum())
            # separability test over all i<i', j<j' (4-point cross-diff zero)
            sub = M
            if m > 3:
                d1 = sub[:-1, :-1] - sub[:-1, 1:]  # d/dj
                d1b = sub[1:, :-1] - sub[1:, 1:]   # d/dj at i+1
                ok = (d1 == d1b) | ((d1 >= INF) & (d1b >= INF))
                tot["sep_ok"] += int(ok.sum())
                tot["sep_bad"] += int((~ok).sum())
            # Monge (anti?) check on consecutive pairs
            if m > 3:
                s1 = M[:-1, :-1] + M[1:, 1:]
                s2 = M[:-1, 1:] + M[1:, :-1]
                ok = (s1 <= s2) | (s1 >= INF)
                tot["monge_ok"] += int(ok.sum())
                tot["monge_bad"] += int((~ok).sum())
            if (a, b) == (3, 1):  # W->E: report best crossings
                mn = M.min()
                loc = np.argwhere(M == mn)
                lines.append(f"W->E min={mn if mn<INF else 'inf'} at {loc[:6].tolist()} "
                             f"finite pairs={int(fin.sum())}/{m*m}")
    print(r, "\n  " + "\n  ".join(lines), flush=True)
print(tot)

# Where is the center crossing, and how good is it vs best?
for r in names[:6]:
    M = T1[r][3][1]
    mid = (M.shape[0] - 1) // 2
    print(r, "center W->E:", int(M[mid][mid]), " best:", int(M.min()))
