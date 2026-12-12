#!/usr/bin/env python3
"""Day 11 p2 via exact integer-interval backward preimages.

Demand set D_i = set of accumulator values after line i that still lead to
final == 2026. Start D_end = {2026} as half-open integer interval [2026,2027).
Backward through each instruction, preimage of an interval [lo,hi):
  add v  taken: y in [lo-v, hi-v)      & cond(y)
  flip c taken: y in [c-hi+1, c-lo+1)  & cond(y)
  skip:        x in [lo,hi)            & !cond(x)
cond "<t" is (-inf,t); ">t" is [t+1,inf); negations swap complements.
All endpoints stay integral; merge overlapping/adjacent integer intervals.
Answer: total integers in D_0. Verified on example (must give the puzzle's
40 exact points) and against forward re-run of every produced integer.
"""
import sys
from solve import parse

NEG = float("-inf")
POS = float("inf")


def clip(a1, a2, b1, b2):
    lo = a1 if (a1 == NEG or b1 == NEG or a1 >= b1) else b1
    hi = a2 if (a2 == POS or b2 == POS or a2 <= b2) else b2
    return (lo, hi) if lo < hi else None


def pre_interval(iv, step, cond):
    lo, hi = iv
    kind, v = step
    out = []
    # taken branch
    if kind == "add":
        t = (lo - v, hi - v)
    else:
        t = (v - hi + 1, v - lo + 1)
    if cond is None:
        out.append(t)
    else:
        op, thr = cond
        c = (NEG, thr) if op == "<" else (thr + 1, POS)
        r = clip(*t, *c)
        if r:
            out.append(r)
        # skipped branch: acc unchanged, condition false on x
        cnot = (thr, POS) if op == "<" else (NEG, thr + 1)
        r = clip(lo, hi, *cnot)
        if r:
            out.append(r)
    return out


def merge(ivs):
    ivs = sorted(ivs)
    out = []
    for lo, hi in ivs:
        if out and lo <= out[-1][1]:
            if hi > out[-1][1]:
                out[-1][1] = hi
        else:
            out.append([lo, hi])
    return [tuple(x) for x in out]


def solve(prog, target=2026):
    cur = [(target, target + 1)]
    for step, cond in reversed(prog):
        nxt = []
        for iv in cur:
            nxt.extend(pre_interval(iv, step, cond))
        if not nxt:
            return []
        cur = merge(nxt)
    return cur


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    prog = parse(path)
    ivs = solve(prog)
    total = 0
    from solve import run
    for lo, hi in ivs:
        assert lo != NEG and hi != POS
        assert hi - lo <= 2000, f"fat interval {lo}..{hi}: expansion not pointlike"
        for x in range(lo, hi):
            assert run(prog, x) == 2026
        total += hi - lo
    print(f"p2 {total}")


if __name__ == "__main__":
    main()
