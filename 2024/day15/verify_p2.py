"""Day 15 Part 2 verification against published facts only.

Gate A (structure): all 12 intermediate diagrams the puzzle publishes for the
wall-following example are reproduced exactly. (That example publishes no
number; its true GPS is 618 — an earlier 1412 in my notes was invented, not
found in the text. Distrust the datasheet, including my own.)
Gate B (number): the scaled big example (10x10 map + 700 moves as printed in
puzzle.md) sums to 9021, exactly as stated.
"""
import re, sys

sys.path.insert(0, '.')
from solve import parse, scale, movers, MOV, simulate_p2

pm = open('puzzle_p2.md').read()

# --- Gate A ---
seg_all = pm  # the example's map+moves are followed by a 'Move x:' narration block; grab moves right after the map
seg = pm[pm.index('consider this situation'):]
states = [b for b in re.findall(r'#{14}(?:\n.{14})+\n#{14}', seg)]
rows_small = pm[pm.index('consider this situation'):]
lines_small = rows_small.split('\n')
gi = next(k for k, l in enumerate(lines_small) if l.startswith('#######'))
grid_small = []
i = gi
while i < len(lines_small) and lines_small[i].startswith('#'):
    grid_small.append(lines_small[i]); i += 1
msmall = next(l.strip() for l in lines_small[i:] if l.strip() and set(l.strip()) <= set('<>^v'))
assert msmall == '<vv<<^^<<^^', msmall

G = scale(grid_small)
r, c = next((r, c) for r in range(len(G)) for c in range(len(G[0])) if G[r][c] == '@')
log = ['\n'.join(''.join(row) for row in G)]
for m in msmall:
    dr, dc = MOV[m]
    nr, nc = r + dr, c + dc
    if G[nr][nc] == '#':
        log.append(log[-1]); continue
    mv = movers(G, nr, nc, dr, dc)
    if mv is None:
        log.append(log[-1]); continue
    out = [row[:] for row in G]
    for rr, cc in mv:
        out[rr][cc] = '.'; out[rr][cc + 1] = '.'
    for rr, cc in mv:
        nr2, nc2 = rr + dr, cc + dc if dc else cc
        out[nr2][nc2] = '['; out[nr2][nc2 + 1] = ']'
    out[r][c] = '.'; out[nr][nc] = '@'
    G = out; r, c = nr, nc
    log.append('\n'.join(''.join(row) for row in G))

badA = [k for k in range(len(states)) if log[k] != states[k]]
print('gate A wall-following intermediates:', 'PASS (all %d)' % len(states) if not badA else f'FAIL {badA}')

# --- Gate B ---
pmm = open('puzzle.md').read()
run_m = re.search(r'(?:[<>^v]{50,}\n)+', pmm)
maps = list(re.finditer(r'(?:^|\n)(#{10,}\n(?:#[^\n]+\n)+#{10,})', pmm[:run_m.start()]))
grid_big = maps[-1].group(1).strip().split('\n')
mv_big = ''.join(run_m.group(0).split())
total = simulate_p2(grid_big, mv_big)
print(f'gate B big scaled example: {total} (stated 9021)', 'PASS' if total == 9021 else 'FAIL')

if not badA and total == 9021:
    g, mv = parse(open('input.txt').read())
    print('p2 REAL ANSWER:', simulate_p2(g, mv))
