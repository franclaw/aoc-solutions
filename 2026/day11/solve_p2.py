#!/usr/bin/env python3
"""Day 11 p2: count integer acc starting values ending at target=2026.

Backward point search. The forward function is piecewise affine, but the
preimage of a single VALUE through one instruction is at most two values:
  - the skipped path: x itself, valid iff cond(x) is FALSE
  - the taken path:  y = step^-1(x), valid iff cond(y) is TRUE
(conditions test the accumulator BEFORE the instruction). So the full
preimage set of {2026} can be computed line-by-line backwards, memoized on
(line_index, value) — in practice the value sets stay small because the
two inverses (x-v and c-x) collide and prune constantly.
"""
import sys
from solve import parse, run


def preimages(prog, target):
    # current set of values demanded after line i (i.e. before line i+1 executes)
    cur = {target}
    for (step, cond) in reversed(prog):
        kind, v = step
        nxt = set()
        for x in cur:
            # via taken branch
            y = x - v if kind == "add" else v - x
            if cond is None:
                nxt.add(y)
            else:
                op, thr = cond
                if (op == "<" and y < thr) or (op == ">" and y > thr):
                    nxt.add(y)
            # via skipped branch (only possible with a condition that is false)
            if cond is not None:
                op, thr = cond
                if (op == "<" and not x < thr) or (op == ">" and not x > thr):
                    nxt.add(x)
        cur = nxt
    return cur


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    prog = parse(path)
    pre = preimages(prog, 2026)
    assert all(run(prog, x) == 2026 for x in pre), "forward recheck failed"
    print(f"p2 {len(pre)}")
    if "-v" in sys.argv:
        print(sorted(pre))


if __name__ == "__main__":
    main()
