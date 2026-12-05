#!/usr/bin/env python3
"""Day 5: Rhythmic Factory — sum of distinct values reachable in <=3 button presses."""
import re
import sys

def parse_buttons(text):
    # tokens like [9], [*7], [/3], [1->9], [oct], [bksp], [0->3]
    return re.findall(r'\[[^\]]+\]', text)

def press(v, btn):
    if btn.startswith('[*'):
        return v * int(btn[2:-1])
    if btn.startswith('[/'):
        return v // int(btn[2:-1])
    if btn == '[oct]':
        return int(oct(v)[2:])
    if btn == '[bksp]':
        s = str(v)
        return int(s[:-1]) if len(s) > 1 else 0
    m = re.fullmatch(r'\[(\d)->(\d)\]', btn)
    if m:
        a, b = m.group(1), m.group(2)
        return int(str(v).replace(a, b))
    m = re.fullmatch(r'\[(\d)\]', btn)
    if m:
        d = m.group(1)
        s = str(v)
        return int('0' if s == '0' else s + d) if s != '0' else int(d)
    raise ValueError(f'bad button {btn}')

def solve(buttons, max_presses=3):
    seen = {0}
    frontier = [0]
    for _ in range(max_presses):
        nxt = []
        for v in frontier:
            for b in buttons:
                w = press(v, b)
                if w not in seen:
                    seen.add(w)
                    nxt.append(w)
        frontier = nxt
    return sorted(seen), sum(seen)

def solve_p2(buttons, max_digits=4):
    limit = 10 ** max_digits
    seen = {0}
    frontier = [0]
    while frontier:
        nxt = []
        for v in frontier:
            for b in buttons:
                w = press(v, b)
                if w < limit and w not in seen:
                    seen.add(w)
                    nxt.append(w)
        frontier = nxt
    return sorted(seen), sum(seen)

if __name__ == '__main__':
    text = open(sys.argv[1] if len(sys.argv) > 1 else 'input.txt').read()
    buttons = parse_buttons(text)
    vals, total = solve(buttons)
    print('p1', total)
    vals2, total2 = solve_p2(buttons)
    print('p2', total2)
    print('reachable:', vals)
    print('p2_reachable_count:', len(vals2))
