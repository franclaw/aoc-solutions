#!/usr/bin/env python3
"""Day 7 (Lava Flows) clean solver: union-find with offsets, exact Fractions.
pos[node] = pos[root] + off[node]; anchored roots carry absolute position.
Every line is re-verified; contradictions and unresolvable lines are reported."""
import re, sys
from fractions import Fraction as F

def solve(lines):
    parent, off, anchor = {}, {}, {}
    errors = []
    def find(n):
        r, ox, oy = n, F(0), F(0)
        if n in parent:
            rr, rx, ry = find(parent[n])
            ox, oy = off[n][0] + rx, off[n][1] + ry
            parent[n] = rr
            return parent[n], ox, oy
        return n, F(0), F(0)
    def link_roots(ra, oa, rb, ob):
        # impose pos[ra] + oa == pos[rb] + ob  (pos[r] means anchor/absolute value of root)
        if ra == rb:
            if (oa, oy_o := None) and oa != ob:
                errors.append(f"CONFLICT in-component ra={ra}")
            return
        aa, ab = anchor.get(ra), anchor.get(rb)
        if aa and ab and (aa[0] + oa[0] != ab[0] + ob[0] or aa[1] + oa[1] != ab[1] + ob[1]):
            errors.append(f"ANCHOR-CONFLICT {ra} vs {rb}")
        # attach rb under ra: pos[rb] = pos[ra] + (oa - ob)
        d = (oa[0] - ob[0], oa[1] - ob[1])
        parent[rb] = ra; off[rb] = d
        if aa and not ab: anchor[rb] = (aa[0] + d[0], aa[1] + d[1])
        elif ab and not aa: anchor[ra] = (ab[0] - d[0], ab[1] - d[1])
    def put_anchor(n, v):
        r, ox, oy = find(n)
        want = (v[0] - ox, v[1] - oy)
        if r in anchor:
            if anchor[r] != want: errors.append(f"ANCHOR-CONFLICT at {n}")
        else: anchor[r] = want
    deferred = []
    def do_line(l):
        m = re.match(r'^([A-Z]+) is at (-?\d+),(-?\d+)$', l)
        if m: return put_anchor(m[1], (F(m[2]), F(m[3])))
        m = re.match(r'^([A-Z]+) is ([-+]?\d+),([-+]?\d+) from ([A-Z]+)$', l)
        if m:
            n, dx, dy, b = m[1], F(m[2]), F(m[3]), m[4]
            rn, nx_, ny_ = find(n); rb, bx_, by_ = find(b)
            return link_roots(rn, (nx_ + dx, ny_ + dy), rb, (bx_, by_))
        m = re.match(r'^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$', l)
        if m:
            n, b, c = m.groups()
            rn, nxx, nyy = find(n); rb, bxx, byy = find(b); rc, cxx, cyy = find(c)
            roots = {rn, rb, rc}
            if len(roots) == 1:
                if 2*nxx != bxx + cxx or 2*nyy != byy + cyy: errors.append(f"CONFLICT {l}")
                return
            if len(roots) == 3:
                deferred.append(l); return
            if rn == rb:  # rc distinct: pos[rc] = pos[rn] + (2on - ob - oc)
                k = (2*nxx - bxx - cxx, 2*nyy - byy - cyy)
                return link_roots(rn, (F(0), F(0)), rc, (-k[0], -k[1]))
            if rn == rc:
                k = (2*nxx - bxx - cxx, 2*nyy - byy - cyy)
                return link_roots(rn, (F(0), F(0)), rb, (-k[0], -k[1]))
            # rb == rc, n distinct: pos[rn] = pos[rb] + ((ob+oc)/2 - on)
            k = ((bxx + cxx)/2 - nxx, (byy + cyy)/2 - nyy)
            return link_roots(rb, (F(0), F(0)), rn, (-k[0], -k[1]))
        errors.append(f"PARSE-FAIL {l}")
    pending = list(lines)
    while pending:
        deferred.clear()
        for l in pending: do_line(l)
        nxt = list(deferred)
        if nxt == pending: break  # fixpoint: deferred can't progress further
        pending = nxt
    def pos(n):
        if n not in parent: return None
        r, ox, oy = find(n)
        if r not in anchor: return None
        return (anchor[r][0] + ox, anchor[r][1] + oy)
    return pos, errors, deferred

if __name__ == '__main__':
    ex = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B""".splitlines()
    pos, errs, dfr = solve(ex)
    s = pos("SHOVEL")
    assert s == (F(10185), F(13797)) and not errs and not dfr, f"EXAMPLE FAIL {s} {errs} {dfr}"
    print("example OK: SHOVEL =", s)

    lines = [l.strip() for l in open('input.txt') if l.strip()]
    pos, errs, dfr = solve(lines)
    print("errors:", len(errs)); [print("  ", e) for e in errs[:5]]
    print("deferred (unresolvable):", len(dfr)); [print("  ", l) for l in dfr[:5]]
    names = set()
    for l in lines:
        for tok in re.findall(r'[A-Z]+', re.sub(r' is at | is | from | between | and ', ' ', l)):
            if tok != 'IS': names.add(tok)
    det = sorted(n for n in names if pos(n))
    print(f"names={len(names)} determined={len(det)}")
    for probe in ("X", "NGSRPC", "SHOVEL"):
        p = pos(probe)
        if p: print(f"{probe} = {p[0]},{p[1]}  (= {float(p[0])},{float(p[1])})")
        else: print(f"{probe} = UNDETERMINED")
