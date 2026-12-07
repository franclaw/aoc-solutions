#!/usr/bin/env python3
import re, sys

AT = re.compile(r'^([A-Z]+) is at ([-+]?\d+),([-+]?\d+)$')
FROM = re.compile(r'^([A-Z]+) is ([-+]?\d+),([-+]?\d+) from ([A-Z]+)$')
BETWEEN = re.compile(r'^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$')

def solve(lines):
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
        m = FROM.match(ln)
        if m:
            pending.append(('from', m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)))
            continue
        m = BETWEEN.match(ln)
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
                    assert (ax + bx) % 2 == 0 and (ay + by) % 2 == 0, name
                    known[name] = ((ax + bx) // 2, (ay + by) // 2)
                    changed = True
                else:
                    still.append(item)
        pending = still
    return known, pending

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else 'input.txt'
    with open(path) as f:
        known, pending = solve(f)
    x, y = known['SHOVEL']
    print(f'p1 {x},{y}')
    if pending:
        print(f'WARNING: {len(pending)} unresolved constraints', file=sys.stderr)

if __name__ == '__main__':
    main()
