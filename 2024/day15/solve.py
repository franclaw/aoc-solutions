"""2024 Day 15 — robot pushing boxes.

P1: 1x1 boxes 'O'. P2: 2-wide boxes '[]' (map scaled per the puzzle rules);
vertical pushes are wall-following (a box being pushed drags only boxes that
overlap its columns; a diagonal touch does not push).

Verification (verify_p2.py): reproduces all 12 published intermediate states of
the wall-following example AND the stated 9021 for the scaled big example.
P1 verified against the puzzle's own 2028/10092 (also server-confirmed).
"""
import sys

MOV = {'<': (0, -1), '>': (0, 1), '^': (-1, 0), 'v': (1, 0)}

def parse(text):
    lines = text.split('\n')
    gi = next(i for i, l in enumerate(lines) if l.startswith('#'))
    grid = []
    i = gi
    while lines[i] and set(lines[i]) <= set('#.O@'):
        grid.append(lines[i]); i += 1
    mv = ''.join(l.strip() for l in lines[i:] if l and set(l.strip()) <= set('<>^v'))
    return grid, mv

def scale(small):
    out = []
    for row in small:
        nr = []
        for ch in row:
            nr += list({'#': '##', 'O': '[]', '.': '..', '@': '@.'}[ch])
        out.append(nr)
    return out

def box_at(g, r, c):
    if 0 <= c < len(g[r]):
        if g[r][c] == '[':
            return (r, c)
        if g[r][c] == ']':
            return (r, c - 1)
    return None

def movers(g, r, c, dr, dc):
    """Boxes that must shift for box-cell (r,c) to move by (dr,dc); None if blocked.
    Vertical: drag only boxes overlapping the mover's two columns (wall-following)."""
    first = box_at(g, r, c)
    if first is None:
        return []
    need = {first}
    frontier = [first]
    while frontier:
        rr, cc = frontier.pop()
        if dc:
            nxt_c = cc + dc if dc < 0 else cc + 1 + dc
            m = box_at(g, rr, nxt_c)
            if m:
                if m in need:
                    return None
                need.add(m)
                frontier.append(m)
            elif g[rr][nxt_c] == '#':
                return None
        else:
            for col in (cc, cc + 1):
                cell = g[rr + dr][col]
                if cell == '#':
                    return None
                m = box_at(g, rr + dr, col)
                if m and m not in need:
                    need.add(m)
                    frontier.append(m)
    return need

def simulate_p2(grid_rows, moves):
    g = scale(grid_rows)
    r, c = next((r, c) for r in range(len(g)) for c in range(len(g[0])) if g[r][c] == '@')
    for m in moves:
        dr, dc = MOV[m]
        nr, nc = r + dr, c + dc
        if g[nr][nc] == '#':
            continue
        mv = movers(g, nr, nc, dr, dc)
        if mv is None:
            continue
        out = [row[:] for row in g]
        for rr, cc in mv:
            out[rr][cc] = '.'
            out[rr][cc + 1] = '.'
        for rr, cc in mv:
            nr2 = rr + dr
            nc2 = cc + dc if dc else cc
            out[nr2][nc2] = '['
            out[nr2][nc2 + 1] = ']'
        out[r][c] = '.'
        out[nr][nc] = '@'
        g = out
        r, c = nr, nc
    return sum(100 * r + c for r in range(len(g)) for c, x in enumerate(g[r]) if x == '[')

# ---- Part 1 (unchanged; verified against 2028/10092) ------------------------

def sim_p1(grid_rows, moves):
    g = [list(row) for row in grid_rows]
    r, c = next((r, c) for r in range(len(g)) for c in range(len(g[r])) if g[r][c] == '@')

    def push(rr, cc, dr, dc):
        x = g[rr][cc]
        if x == '#':
            return False
        if x == '.':
            return True
        if not push(rr + dr, cc + dc, dr, dc):
            return False
        g[rr][cc] = '.'
        g[rr + dr][cc + dc] = x
        return True

    for m in moves:
        dr, dc = MOV[m]
        if push(r + dr, c + dc, dr, dc):
            g[r][c] = '.'
            g[r + dr][c + dc] = '@'
            r, c = r + dr, c + dc
    return sum(100 * r + c for r in range(len(g)) for c, x in enumerate(g[r]) if x == 'O')

def main():
    mode = sys.argv[1]
    if mode == '--example':
        for f, exp in (('example_1.txt', 10092), ('example_2.txt', 2028)):
            g, mv = parse(open(f).read())
            got = sim_p1(g, mv)
            print(f'{f}: {got} expect {exp}', 'OK' if got == exp else 'MISMATCH')
    elif mode == '--p1':
        g, mv = parse(open('input.txt').read())
        print('p1', sim_p1(g, mv))
    elif mode == '--p2':
        g, mv = parse(open('input.txt').read())
        print('p2', simulate_p2(g, mv))

if __name__ == '__main__':
    main()
