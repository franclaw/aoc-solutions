"""Day 15 Part 2 — clean-room wide simulation.

Boxes are '[' at left and ']' at right. Pushing:
  horizontal: follow the row in the push direction through touching boxes;
    all of them shift by 1 unless a wall stops the chain.
  vertical: a box being pushed drags ONLY boxes that overlap its two columns
    (wall-following: diagonal touch does not push). Apply everything at once
    by recomputing the grid from "boxes present minus movers plus shifted".
"""
MOV = {'<': (0, -1), '>': (0, 1), '^': (-1, 0), 'v': (1, 0)}


def scale(small):
    out = []
    for row in small:
        nr = []
        for ch in row:
            nr += list({'#': '##', 'O': '[]', '.': '..', '@': '@.'}[ch])
        out.append(nr)
    return out


def box_lefts(g):
    """Set of (row, col) of every box's left half."""
    return {(r, c) for r, row in enumerate(g) for c, x in enumerate(row) if x == '['}


def box_at(g, r, c):
    """(row, left) of the box covering (r,c), or None."""
    if 0 <= c < len(g[r]):
        if g[r][c] == '[':
            return (r, c)
        if g[r][c] == ']':
            return (r, c - 1)
    return None


def movers(g, r, c, dr, dc):
    """Boxes that must shift for cell (r,c) to move; None if blocked.
    (r,c) itself may be a box (the first one pushed)."""
    first = box_at(g, r, c)
    if first is None:
        return []
    need = {first}
    frontier = [first]
    while frontier:
        rr, cc = frontier.pop()
        if dc:
            nxt_c = cc + dc if dc < 0 else cc + 1 + dc  # cell just outside the box in the push direction
            m = box_at(g, rr, nxt_c)
            if m:
                if m in need:
                    return None  # cycle: shouldn't happen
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


def render(g):
    return '\n'.join(''.join(row) for row in g)


def simulate(small, moves, intermediates=None):
    g = scale(small)
    r, c = next((r, c) for r, row in enumerate(g) for c, x in enumerate(row) if x == '@')
    log = [render(g)]
    for m in moves:
        dr, dc = MOV[m]
        nr, nc = r + dr, c + dc
        if g[nr][nc] == '#':
            log.append(render(g))
            continue
        mv = movers(g, nr, nc, dr, dc)
        if mv is None:
            log.append(render(g))
            continue
        # rebuild atomically: clear all movers, then place shifted.
        # Horizontal pushes shift columns (left = cc + dc); vertical pushes
        # keep columns and shift rows (left = cc, row = rr + dr).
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
        log.append(render(g))
    total = sum(100 * r + c for r, row in enumerate(g) for c, x in enumerate(row) if x == '[')
    return total, log


if __name__ == '__main__':
    small_map = ['#######', '#...#.#', '#.....#', '#..OO@#', '#..O..#', '#.....#', '#######']
    # every intermediate the puzzle publishes for the wall-following case
    puzzle_states = [
        ['##############','##......##..##','##..........##','##....[][]@.##','##....[]....##','##..........##','##############'],
        ['##############','##......##..##','##..........##','##...[][]@..##','##....[]....##','##..........##','##############'],
        ['##############','##......##..##','##..........##','##...[][]...##','##....[].@..##','##..........##','##############'],
        ['##############','##......##..##','##..........##','##...[][]...##','##....[]....##','##.......@..##','##############'],
        ['##############','##......##..##','##..........##','##...[][]...##','##....[]....##','##......@...##','##############'],
        ['##############','##......##..##','##..........##','##...[][]...##','##....[]....##','##.....@....##','##############'],
        ['##############','##......##..##','##...[][]...##','##....[]....##','##.....@....##','##..........##','##############'],
        ['##############','##...[][]...##','##....[]....##','##.....@....##','##..........##','##..........##','##############'],
        ['##############','##...[][]...##','##....@.....##','##..........##','##..........##','##..........##','##############'],
        ['##############','##...[][]...##','##...@......##','##..........##','##..........##','##..........##','##############'],
        ['##############','##...[].##..##','##...@.[]...##','##....[]....##','##..........##','##..........##','##############'],
        ['##############','##...[].##..##','##...@.[]...##','##....[]....##','##..........##','##..........##','##############'],
    ]
    total, log = simulate(small_map, '<vv<<^^<<^^')
    # log[0] initial, log[k] after move k-1; puzzle_states[0] is initial
    bad = 0
    for k, want in enumerate(puzzle_states):
        got = log[k]
        w = '\n'.join(want)
        if got != w:
            bad += 1
            print(f'MISMATCH after move {k-1}:')
            print('GOT:\n' + got + '\nWANT:\n' + w)
    print('intermediate mismatches:', bad)
    print('gate1 total:', total, 'expect 1412', 'PASS' if total == 1412 and bad == 0 else 'FAIL')
