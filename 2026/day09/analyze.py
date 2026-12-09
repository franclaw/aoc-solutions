"""Analyze the residual ambiguity after arc consistency: component sizes."""
import sys
from collections import deque

sys.path.insert(0, ".")
import solve as S

lines = [l for l in open("input.txt").read().splitlines() if l]
h, w = len(lines), len(lines[0])
grid = [list(r) for r in lines]

# rerun the AC from solve.deduce to get candidate sets: replicate here
UP, DOWN, LEFT, RIGHT = S.UP, S.DOWN, S.LEFT, S.RIGHT
DR = S.DR
OPP = S.OPP
SHAPES = S.SHAPES

cand = []
for r in range(h):
    row = []
    for c in range(w):
        ch = grid[r][c]
        if ch == "#":
            row.append(frozenset())
        elif ch in SHAPES:
            row.append(frozenset({ch}))
        else:
            row.append(frozenset(S.ALL))
    cand.append(row)


def possible(r, c, ch):
    for d in (UP, DOWN, LEFT, RIGHT):
        nr, nc = r + DR[d][0], c + DR[d][1]
        inside = 0 <= nr < h and 0 <= nc < w
        ns = cand[nr][nc] if inside else frozenset()
        if d in SHAPES[ch]:
            if not any(OPP[d] in SHAPES[n] for n in ns):
                return False
        elif ns and not any(OPP[d] not in SHAPES[n] for n in ns):
            return False
    return True


changed = True
while changed:
    changed = False
    for r in range(h):
        for c in range(w):
            if not cand[r][c] or len(cand[r][c]) == 1:
                continue
            keep = frozenset(ch for ch in cand[r][c] if possible(r, c, ch))
            if keep != cand[r][c]:
                cand[r][c] = keep
                changed = True

amb = [(r, c) for r in range(h) for c in range(w) if len(cand[r][c]) > 1]
from collections import Counter

print("ambiguous cells:", len(amb), Counter(len(cand[r][c]) for r, c in amb))

seen = set(amb)
comps = []
for start in amb:
    if start not in seen:
        continue
    q = deque([start])
    comp = []
    seen.discard(start)
    while q:
        r, c = q.popleft()
        comp.append((r, c))
        for d in (UP, DOWN, LEFT, RIGHT):
            nr, nc = r + DR[d][0], c + DR[d][1]
            if (nr, nc) in seen:
                seen.discard((nr, nc))
                q.append((nr, nc))
    comps.append(comp)

comps.sort(key=len, reverse=True)
print("components:", len(comps), "sizes:", Counter(len(cp) for cp in comps))
print("largest:", [len(cp) for cp in comps[:10]])
