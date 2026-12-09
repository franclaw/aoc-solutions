"""Enumerate every locally-consistent completion of each ambiguous region."""
import sys
from collections import Counter, deque

sys.path.insert(0, ".")
import solve as S
from ac import candidates


def component_completions(cand, cells, limit=100000):
    """All assignments of in-region shapes that are mutually consistent.

    Constraints against already-determined neighbours are enforced by the
    arc-consistency of `cand`, so only in-region pairs need checking here.
    """
    idx = set(cells)
    nbrs = {
        rc: [
            (rc[0] + S.DR[d][0], rc[1] + S.DR[d][1])
            for d in (S.UP, S.DOWN, S.LEFT, S.RIGHT)
            if (rc[0] + S.DR[d][0], rc[1] + S.DR[d][1]) in idx
        ]
        for rc in cells
    }
    order = sorted(cells, key=lambda rc: -len(nbrs[rc]))
    assign = {}
    sols = []

    def ok(rc, ch):
        r, c = rc
        for d in (S.UP, S.DOWN, S.LEFT, S.RIGHT):
            n = (r + S.DR[d][0], c + S.DR[d][1])
            if n in assign:
                if (d in S.SHAPES[ch]) != (S.OPP[d] in S.SHAPES[assign[n]]):
                    return False
        return True

    def dfs(i):
        if len(sols) >= limit:
            return
        if i == len(order):
            sols.append(dict(assign))
            return
        rc = order[i]
        for ch in sorted(cand[rc[0]][rc[1]]):
            if ok(rc, ch):
                assign[rc] = ch
                dfs(i + 1)
                del assign[rc]

    dfs(0)
    return sols


def components_of(amb):
    seen = set(amb)
    comps = []
    for start in amb:
        if start not in seen:
            continue
        q = deque([start])
        comp = []
        seen.discard(start)
        while q:
            rc = q.popleft()
            comp.append(rc)
            for d in (S.UP, S.DOWN, S.LEFT, S.RIGHT):
                n = (rc[0] + S.DR[d][0], rc[1] + S.DR[d][1])
                if n in seen:
                    seen.discard(n)
                    q.append(n)
        comps.append(comp)
    comps.sort(key=len, reverse=True)
    return comps


def main(path="input.txt"):
    lines = [l for l in open(path).read().splitlines() if l]
    cand = candidates(lines)
    h, w = len(lines), len(lines[0])
    amb = [(r, c) for r in range(h) for c in range(w) if len(cand[r][c]) > 1]
    comps = components_of(amb)
    counts = []
    for comp in comps:
        counts.append(len(component_completions(cand, comp)))
    print("ambiguous cells:", len(amb), "components:", len(comps))
    print("completion-count histogram:", Counter(counts))
    print("components with >1 completion:", sum(1 for c in counts if c > 1))
    for i in sorted(range(len(comps)), key=lambda i: -counts[i])[:8]:
        print(f"  size={len(comps[i]):3d} completions={counts[i]} at {comps[i][0]}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "input.txt")
