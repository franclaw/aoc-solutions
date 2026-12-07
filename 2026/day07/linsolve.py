#!/usr/bin/env python3
"""Exact rational least-squares / forced-variable analysis over all instructions."""
import re, collections, sys
from fractions import Fraction

AT = re.compile(r'^([A-Z]+) is at (-?\d+),(-?\d+)$')
FR = re.compile(r'^([A-Z]+) is ([-+]?\d+),([-+]?\d+) from ([A-Z]+)$')
BE = re.compile(r'^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$')

def coord_rows(lines):
    """Return rows keyed by NAME for one coordinate at a time.
    Yields (xrow, yrow) per instruction."""
    out = []
    for ln in lines:
        ln = ln.strip()
        if not ln:
            continue
        m = AT.match(ln)
        if m:
            out.append((
                {m.group(1): Fraction(1), '__c__': Fraction(-int(m.group(2)))},
                {m.group(1): Fraction(1), '__c__': Fraction(-int(m.group(3)))},
            ))
            continue
        m = FR.match(ln)
        if m:
            out.append((
                {m.group(1): Fraction(-1), m.group(4): Fraction(1), '__c__': Fraction(-int(m.group(2)))},
                {m.group(1): Fraction(-1), m.group(4): Fraction(1), '__c__': Fraction(-int(m.group(3)))},
            ))
            continue
        m = BE.match(ln)
        if m:
            row = {m.group(2): Fraction(1), m.group(3): Fraction(1),
                   m.group(1): Fraction(-2), '__c__': Fraction(0)}
            out.append((dict(row), dict(row)))
            continue
        raise ValueError('unparsed: ' + ln)
    return out

def analyze(coord_rows, side):
    names = sorted({k for r in coord_rows for k in r if k != '__c__'})
    varmap = {n: i for i, n in enumerate(names)}
    n = len(names)
    A = [[r.get(varmap_none(varmap, k) if False else 0, Fraction(0)) for _ in ()] for r in ()]
    A = []
    for r in coord_rows:
        row = [r.get(names[v], Fraction(0)) for v in range(n)] + [r['__c__']]
        A.append(row)
    piv = {}
    r = 0
    for c in range(n):
        s = next((i for i in range(r, len(A)) if A[i][c] != 0), None)
        if s is None:
            continue
        A[r], A[s] = A[s], A[r]
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]
        for i in range(len(A)):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [a - f * b for a, b in zip(A[i], A[r])]
        piv[c] = r
        r += 1
    inc = [row for row in A if all(x == 0 for x in row[:n]) and row[n] != 0]
    sol = {names[v]: Fraction(0) for v in range(n)}
    for c, ri in piv.items():
        sol[names[c]] = A[ri][n]
    forced = {names[c] for c in piv}
    return sol, forced, len(inc), names

def varmap_none(*a):
    return None

def fixpoint(lines):
    """Integer propagation only kept for the Part 1 self-test path."""
    known = {}
    pending = []
    for ln in lines:
        ln = ln.strip()
        if not ln:
            continue
        m = AT.match(ln)
        if m:
            known[m.group(1)] = (int(m.group(2)), int(m.group(3)))
            continue
        m = FR.match(ln)
        if m:
            pending.append(('from', m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)))
            continue
        m = BE.match(ln)
        if m:
            pending.append(('bet', m.group(1), m.group(2), m.group(3)))
            continue
        raise ValueError('unparsed line: ' + ln)
    changed = True
    while changed:
        changed = False
        still = []
        for item in pending:
            if item[0] == 'from':
                _, name, dx, dy, base = item
                if base in known and name not in known:
                    bx, by = known[base]
                    known[name] = (bx + dx, by + dy)
                    changed = True
                else:
                    still.append(item)
            else:
                _, name, a, b = item
                if a in known and b in known and name not in known:
                    (ax, ay), (bx, by) = known[a], known[b]
                    known[name] = ((ax + bx) // 2, (ay + by) // 2)
                    changed = True
                else:
                    still.append(item)
        pending = still
    return known, pending

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else 'input.txt'
    pairs = coord_rows(open(path).read().splitlines())
    xsol, xforced, xinc, names = analyze([p[0] for p in pairs], 'x')
    ysol, yforced, yinc, _ = analyze([p[1] for p in pairs], 'y')
    forced = xforced & yforced
    print(f'names={len(names)} forced={len(forced)} inconsistent_rows x={xinc} y={yinc}')
    pts = sorted((xsol[n], ysol[n]) for n in forced)
    with open('forced_points.txt', 'w') as f:
        for n in sorted(forced):
            f.write(f'{n} {xsol[n]} {ysol[n]}\n')
    return pts

if __name__ == '__main__':
    main()
