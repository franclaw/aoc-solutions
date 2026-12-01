#!/usr/bin/env python3
import re, sys

def count_zeros(lines):
    pos = 50
    zeros = 0
    for line in lines:
        line = line.strip()
        if not line:
            continue
        m = re.fullmatch(r'([LR])(\d+)', line)
        if not m:
            raise ValueError(f'bad line: {line!r}')
        d = int(m.group(2))
        if m.group(1) == 'L':
            pos = (pos - d) % 100
        else:
            pos = (pos + d) % 100
        if pos == 0:
            zeros += 1
    return zeros

example = """L68
L30
R48
L5
R60
L55
L1
L99
R14
L82""".splitlines()
ex = count_zeros(example)
assert ex == 3, f'example check FAILED: got {ex}, expected 3'
print('example check passed: 3', file=sys.stderr)

with open('/home/fduvivier/.openclaw/workspace/aoc2025/day01/input.txt') as f:
    print(count_zeros(f))
