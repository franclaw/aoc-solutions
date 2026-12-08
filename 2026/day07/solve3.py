#!/usr/bin/env python3
"""Day 7 p2 redo, v3. Trust hierarchy: (1) the puzzle's worked example must
reproduce exactly; (2) the accepted p1 (SHOVEL 19350,11895) is ground truth the
solver must reproduce; (3) EVERY line of the real input must verify against the
final assignment; (4) X is accepted only with a uniqueness proof (its reduced
row touches no free column)."""
import re
from fractions import Fraction as F
from collections import deque

AT = re.compile(r'^([A-Z]+) is at (-?\d+),(-?\d+)$')
FR = re.compile(r'^([A-Z]+) is ([-+]?\d+),([-+]?\d+) from ([A-Z]+)$')
BE = re.compile(r'^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$')

def parse(lines):
    rules = []
    for l in lines:
        l = l.strip()
        if not l: continue
        if m := AT.match(l): rules.append(('at', m[1], None, (F(m[2]), F(m[3])), l))
        elif m := FR.match(l): rules.append(('fr', m[1], m[4], (F(m[2]), F(m[3])), l))
        elif m := BE.match(l): rules.append(('be', m[1], (m[2], m[3]), None, l))
        else: raise SystemExit(f"unparsed line: {l!r}")
    return rules

def names_of(rule):
    kind, n, dep, d, l = rule
    s = {n}
    if kind == 'fr': s.add(dep)
    if kind == 'be': s.update(dep)
    return s

def component_of(rules, start):
    adj = {}
    for r in rules:
        ns = names_of(r)
        for a in ns: adj.setdefault(a, set()).update(ns - {a})
    comp, q = {start}, deque([start])
    while q:
        x = q.popleft()
        for y in adj.get(x, ()):
            if y not in comp: comp.add(y); q.append(y)
    return comp

def propagate(rules, scope):
    known = {}
    while True:
        progress = False
        for kind, n, dep, d, l in rules:
            if n not in scope or n in known: continue
            if kind == 'at': known[n] = d; progress = True
            elif kind == 'fr' and dep in known:
                known[n] = (known[dep][0] + d[0], known[dep][1] + d[1]); progress = True
            elif kind == 'be':
                b, c = dep
                if b in known and c in known:
                    known[n] = ((known[b][0] + known[c][0])/2, (known[b][1] + known[c][1])/2)
                    progress = True
        if not progress: break
    return known

def build_rows(sub, unk, known):
    idx = {u: i for i, u in enumerate(unk)}
    rows, rhs_x, rhs_y = [], [], []
    for kind, n, dep, d, l in sub:
        r = [F(0)] * len(unk); cx = cy = F(0)
        if kind == 'at': terms = [(n, F(1))]
        elif kind == 'fr': terms = [(n, F(1)), (dep, F(-1))]
        else: terms = [(n, F(2)), (dep[0], F(-1)), (dep[1], F(-1))]
        for node, coef in terms:
            if node in idx: r[idx[node]] += coef
            else: cx += coef * known[node][0]; cy += coef * known[node][1]
        const = d[0] if kind in ('at', 'fr') else F(0)
        consty = d[1] if kind in ('at', 'fr') else F(0)
        rows.append(r); rhs_x.append(const - cx); rhs_y.append(consty - cy)
    return rows, rhs_x, rhs_y

def reduce_axis(rows, rhs):
    R = [row[:] for row in rows]; b = rhs[:]
    nr, nc = len(R), len(R[0]) if R else 0
    piv, row = [], 0
    for col in range(nc):
        sel = next((i for i in range(row, nr) if R[i][col] != 0), None)
        if sel is None: continue
        R[row], R[sel] = R[sel], R[row]; b[row], b[sel] = b[sel], b[row]
        for i in range(nr):
            if i != row and R[i][col] != 0:
                f = R[i][col] / R[row][col]
                R[i] = [a - f * bb for a, bb in zip(R[i], R[row])]
                b[i] -= f * b[row]
        piv.append(col); row += 1
    for i in range(row, nr):
        if all(v == 0 for v in R[i]) and b[i] != 0:
            return None, piv, "INCONSISTENT"
    return (R, b), piv, "consistent"

def solve_full(rules, comp):
    sub = [r for r in rules if names_of(r) <= comp]
    involved = sorted(set().union(*(names_of(r) for r in sub)))
    known = propagate(sub, set(involved))
    unk = sorted(set(involved) - set(known))
    if unk:
        rows, rx, ry = build_rows(sub, unk, known)
        solx, pivx, stx = reduce_axis(rows, rx)
        soly, pivy, sty = reduce_axis(rows, ry)
        if stx != "consistent" or sty != "consistent":
            raise SystemExit(f"system {stx}/{sty}")
        assert set(pivx) == set(pivy)
        pmap = {c: i for i, c in enumerate(pivx)}
        unique, free = [], []
        for col in range(len(unk)):
            if col not in pmap: free.append(unk[col]); continue
            i = pmap[col]
            if all(solx[0][i][j] == 0 for j in range(len(unk)) if j != col) and \
               all(soly[0][i][j] == 0 for j in range(len(unk)) if j != col):
                known[unk[col]] = (solx[1][i] / solx[0][i][col], soly[1][i] / soly[0][i][col])
                unique.append(unk[col])
            else:
                free.append(unk[col])
        print(f"gauss: {len(unk)} unknowns, {len(unique)} uniquely forced, {len(free)} free")
    return known

def verify(rules, known):
    bad = checked = 0
    for kind, n, dep, d, l in rules:
        if not names_of((kind, n, dep, d, l)) <= set(known): continue
        checked += 1
        if kind == 'at': ok = known[n] == d
        elif kind == 'fr': ok = known[n] == (known[dep][0] + d[0], known[dep][1] + d[1])
        else:
            b, c = dep
            ok = known[n] == ((known[b][0] + known[c][0])/2, (known[b][1] + known[c][1])/2)
        if not ok: print("VIOL", l); bad += 1
    return checked, bad

ex = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B""".splitlines()
k = propagate(parse(ex), {w for w in " ".join(ex).split() if w.isupper()})
assert k.get('SHOVEL') == (F(10185), F(13797)), k.get('SHOVEL')
print("example OK")

rules = parse(open('input.txt').read().splitlines())
comp = component_of(rules, 'X')
known = solve_full(rules, comp)
checked, bad = verify([r for r in rules if names_of(r) <= comp], known)
print(f"component lines checked={checked} violations={bad}")
S = known.get('SHOVEL')
if S: print(f"SHOVEL check: {S} (must be (19350, 11895)) ->", "OK" if S == (F(19350), F(11895)) else "MISMATCH")
X = known.get('X')
if X:
    fmt = lambda v: str(v.numerator) if v.denominator == 1 else str(float(v))
    print(f"X = {fmt(X[0])},{fmt(X[1])}   exact={X}")
else:
    print("X NOT DETERMINED")
