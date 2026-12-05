#!/usr/bin/env python3
"""Day 5 p2: sum of ALL distinct values reachable in any number of presses.

Screen shows at most four digits: a press whose result would exceed 9999 does
nothing. States are therefore bounded 0..9999; plain BFS over them.
"""
import re
import sys
from collections import deque

def parse_buttons(text):
    return re.findall(r'\[[^\]]+\]', text)

def press(v, btn):
    """Return new value, or None if the press is refused (would exceed 4 digits)."""
    if btn.startswith('[*'):
        w = v * int(btn[2:-1])
    elif btn.startswith('[/'):
        w = v // int(btn[2:-1])
    elif btn == '[oct]':
        w = int(oct(v)[2:])
    elif btn == '[bksp]':
        s = str(v)
        w = int(s[:-1]) if len(s) > 1 else 0
    else:
        m = re.fullmatch(r'\[(\d)->(\d)\]', btn)
        if m:
            w = int(str(v).replace(m.group(1), m.group(2)))
        else:
            m = re.fullmatch(r'\[(\d)\]', btn)
            if not m:
                raise ValueError(f'bad button {btn}')
            d = m.group(1)
            w = int(str(v) + d) if v != 0 else int(d)
    return None if w > 9999 else w

def solve(buttons):
    seen = {0}
    q = deque([0])
    while q:
        v = q.popleft()
        for b in buttons:
            w = press(v, b)
            if w is not None and w not in seen:
                seen.add(w)
                q.append(w)
    return sorted(seen), sum(seen)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--demo':
        vals, total = solve(parse_buttons('[9] [*9] [/2] [1->9] [oct] [bksp]'))
        print('demo reachable:', vals)
        print('demo total', total, '(expect 35332647)', 'OK' if total == 35332647 else 'FAIL')
        sys.exit(0 if total == 35332647 else 1)
    text = open(sys.argv[1] if len(sys.argv) > 1 else 'input.txt').read()
    vals, total = solve(parse_buttons(text))
    print('p2', total)
