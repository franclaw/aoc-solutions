#!/usr/bin/env python3
"""Day 7 Part 1+2 solver.

Part 1: SHOVEL = fixpoint propagation over the instruction constraints (integers).
Part 2: the location literally named X = unique solution of the full linear
system over exact rationals (Gaussian elimination; x and y solve independently
because every instruction couples one coordinate at a time).

Example check: the example_1.txt from the puzzle page carries one *unrelated*
distractor instruction (per the puzzle text), so `X` there resolves freely and
only the SHOVEL line is a meaningful self-test.
"""
import re, sys, os
from fractions import Fraction
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import linsolve as L

def part1(path):
    known, pending = L.fixpoint(open(path).read().splitlines())
    return known['SHOVEL'], len(pending)

def part2(path):
    pairs = L.coord_rows(open(path).read().splitlines())
    xsol, xf, _, names = L.analyze([p[0] for p in pairs], 'x')
    ysol, yf, _, _ = L.analyze([p[1] for p in pairs], 'y')
    assert 'X' in xf and 'X' in yf, 'X is not uniquely determined'
    x, y = xsol['X'], ysol['X']
    dx = Decimal(x.numerator) / Decimal(x.denominator)
    dy = Decimal(y.numerator) / Decimal(y.denominator)
    return dx, dy

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else 'input.txt'
    (sx, sy), unresolved = part1(path)
    print(f'p1 {sx},{sy}')
    if unresolved:
        print(f'NOTE: {unresolved} constraints need the full linear solve', file=sys.stderr)
    try:
        dx, dy = part2(path)
        print(f'p2 {dx},{dy}')
    except AssertionError as e:
        print(f'p2 pending ({e})', file=sys.stderr)

if __name__ == '__main__':
    main()
