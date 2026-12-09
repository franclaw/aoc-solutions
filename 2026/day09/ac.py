"""Shared helpers for Day 9: arc consistency over the connection rules.

Shapes are indexed 0..5 into ORDER; a cell's candidate set is a 6-bit mask.
Directions: 0=up 1=down 2=left 3=right (same as solve.py).
"""
import sys

sys.path.insert(0, ".")
import solve as S  # noqa: E402

ORDER = "|-F7LJ"
DIRS = [S.SHAPES[ch] for ch in ORDER]
BASE = [S.BASE[ch] for ch in ORDER]
ALL6 = (1 << 6) - 1
DIR_MASK = [sum(1 << k for k, ds in enumerate(DIRS) if d in ds) for d in range(4)]
OPP = [S.OPP[d] for d in range(4)]
DR = [S.DR[d] for d in range(4)]


def init(lines):
    """-> (h, w, blocked, nb, masks). nb[idx][d] = neighbour idx or -1."""
    h, w = len(lines), len(lines[0])
    n = h * w
    blocked = [False] * n
    masks = [0] * n
    for r in range(h):
        row = lines[r]
        for c in range(w):
            ch = row[c]
            idx = r * w + c
            if ch == "#":
                blocked[idx] = True
            elif ch in ORDER:
                masks[idx] = 1 << ORDER.index(ch)
            else:
                masks[idx] = ALL6
    nb = [[-1] * 4 for _ in range(n)]
    for r in range(h):
        for c in range(w):
            idx = r * w + c
            if blocked[idx]:
                continue
            for d in range(4):
                nr, nc = r + DR[d][0], c + DR[d][1]
                if 0 <= nr < h and 0 <= nc < w and not blocked[nr * w + nc]:
                    nb[idx][d] = nr * w + nc
    return h, w, blocked, nb, masks


def ac_pass(nb, masks):
    """Arc consistency to fixpoint. False means the board is unsatisfiable."""
    n = len(masks)
    changed = True
    while changed:
        changed = False
        for idx in range(n):
            m = masks[idx]
            if m == 0 or m & (m - 1) == 0:
                continue
            keep = 0
            for k in range(6):
                bit = 1 << k
                if not m & bit:
                    continue
                dk = DIRS[k]
                ok = True
                for d in range(4):
                    u = nb[idx][d]
                    if d in dk:
                        if u < 0 or not (masks[u] & DIR_MASK[OPP[d]]):
                            ok = False
                            break
                    elif u >= 0 and not (masks[u] & ~DIR_MASK[OPP[d]]):
                        ok = False
                        break
                if ok:
                    keep |= bit
            if keep != m:
                if keep == 0:
                    return False
                masks[idx] = keep
                changed = True
    return True
