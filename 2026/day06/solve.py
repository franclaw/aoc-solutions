#!/usr/bin/env python3
"""Day 6: Obscured Airfield — reconstruct the N x N grid from the wire list,
then report the ID of the light in the exact middle.

Reconstruction (no coordinates given, only the adjacency list):
  * a corner is a degree-2 node; the four corners bound the outer face.
  * walking the outer face is deterministic: at a boundary node, the next
    boundary node is the neighbour that is *collinear* with the one we came
    from. Two neighbours a, b of a node v are collinear iff |N(a) & N(b)| == 1
    (only v); perpendicular neighbours sit on a unit square, so they share a
    second common neighbour as well (|N(a) & N(b)| == 2).
  * the first row and first column come from that walk; every interior cell is
    the fourth corner of a unit square:  D = (N(B) & N(C)) - {A}
    for A=(i-1,j-1), B=(i,j-1), C=(i-1,j).
The embedding of a grid graph is rigid up to dihedral symmetry, which fixes the
middle cell, so the choice of starting corner/direction does not matter.
"""
import collections
import os
import re
import sys


def parse(text):
    adj = collections.defaultdict(set)
    for line in text.splitlines():
        for m in re.finditer(r'(\d+)-([\d,]+)', line):
            a = int(m.group(1))
            for b in m.group(2).split(','):
                if b:
                    adj[a].add(int(b))
                    adj[int(b)].add(a)
    for v in adj:
        adj[v].discard(v)
    return {v: frozenset(n) for v, n in adj.items()}


def build_grid(adj):
    nodes = set(adj)
    n2 = len(nodes)
    n = round(n2 ** 0.5)
    assert n * n == n2, f'{n2} nodes is not a square grid'
    assert all(len(v) <= 4 for v in adj.values()), 'degree > 4'
    corners = sorted(v for v, nb in adj.items() if len(nb) == 2)
    assert len(corners) == 4, f'expected 4 corners, got {len(corners)}'

    def collinear(u, a, b):
        """True iff a and b are opposite neighbours of u (straight through)."""
        return len(adj[a] & adj[b]) == 1

    # Walk one edge of the outer face from a corner until the next corner.
    def walk(start, first):
        path = [start, first]
        while len(adj[path[-1]]) != 2:
            prev, cur = path[-2], path[-1]
            nxt = [w for w in adj[cur] if w != prev and collinear(cur, prev, w)]
            assert len(nxt) == 1, f'ambiguous boundary step at {cur}: {nxt}'
            path.append(nxt[0])
        return path

    c0 = corners[0]
    row0 = walk(c0, min(adj[c0]))
    col0 = walk(c0, max(adj[c0]))
    assert len(row0) == n and len(col0) == n, (len(row0), len(col0), n)

    cell = {}              # (i, j) -> node id
    for i, node in enumerate(row0):
        cell[(i, 0)] = node
    for j, node in enumerate(col0):
        assert cell.get((0, j), node) == node
        cell[(0, j)] = node

    for j in range(1, n):
        for i in range(1, n):
            a, b, c = cell[(i - 1, j - 1)], cell[(i, j - 1)], cell[(i - 1, j)]
            cand = (adj[b] & adj[c]) - {a}
            assert len(cand) == 1, f'no unique square completion at {(i, j)}: {cand}'
            cell[(i, j)] = next(iter(cand))

    # Validate: a perfect bijection and every wire is a unit step.
    assert sorted(cell.values()) == sorted(nodes), 'cell assignment is not a bijection'
    edges = {(u, v) for u, nb in adj.items() for v in nb}
    pos = {node: p for p, node in cell.items()}
    for u, v in edges:
        pu, pv = pos[u], pos[v]
        assert abs(pu[0] - pv[0]) + abs(pu[1] - pv[1]) == 1, f'non-adjacent wire {u}-{v}'
    expected = 2 * n * (n - 1)
    assert len(edges) // 2 == expected, f'{len(edges)//2} edges, expected {expected}'
    return cell, n


def solve(text):
    adj = parse(text)
    cell, n = build_grid(adj)
    assert n % 2 == 1, f'grid side {n} is even: no single middle light'
    return cell[((n - 1) // 2, (n - 1) // 2)], n, cell


def solve_p2(text, ref_text, target=2026):
    """Fit the signed-permutation affine map from our arbitrary frame to the
    reference frame fixed by the three anchors in the Part Two text, then report
    the coordinates of light 2026 in that frame."""
    anchors = [(int(a), (int(x), int(y)))
               for a, x, y in re.findall(r'The light with ID (\d+) goes at coordinates (\d+),(\d+)',
                                         ref_text)]
    assert len(anchors) == 3, anchors
    middle, n, cell = solve(text)
    pos = {node: p for p, node in cell.items()}
    (a1, t1), (a2, t2), (a3, t3) = anchors
    p1, p2, p3 = (pos[a] for a in (a1, a2, a3))
    # Solve M @ [dm em] = [d e] for the 2x2 integer matrix M.
    dm = (p2[0] - p1[0], p2[1] - p1[1])
    em = (p3[0] - p1[0], p3[1] - p1[1])
    d = (t2[0] - t1[0], t2[1] - t1[1])
    e = (t3[0] - t1[0], t3[1] - t1[1])
    det = dm[0] * em[1] - dm[1] * em[0]
    assert det != 0, 'anchors are collinear'
    inv = [[em[1], -em[0]], [-dm[1], dm[0]]]        # inverse up to factor det
    rows = []
    for r in range(2):
        # M row r must satisfy M_r . dm = d[r] and M_r . em = e[r]
        num = (d[r] * inv[0][0] + e[r] * inv[1][0], d[r] * inv[0][1] + e[r] * inv[1][1])
        assert num[0] % det == 0 and num[1] % det == 0, 'non-integer transform'
        rows.append((num[0] // det, num[1] // det))
    M = (rows[0], rows[1])
    # A grid-to-grid isometry is exactly a signed permutation matrix.
    assert sorted(abs(v) for row in M for v in row) == [0, 0, 1, 1], f'not a rotation/flip: {M}'

    def map_pt(p):
        return (t1[0] + M[0][0] * (p[0] - p1[0]) + M[0][1] * (p[1] - p1[1]),
                t1[1] + M[1][0] * (p[0] - p1[0]) + M[1][1] * (p[1] - p1[1]))

    for a, t in anchors:
        assert map_pt(pos[a]) == t, f'anchor {a} mismatch: {map_pt(pos[a])} != {t}'
    return map_pt(pos[target])


def render(cell, n):
    w = max(len(str(v)) for v in cell.values())
    out = []
    for j in range(n):
        out.append(' '.join(str(cell[(i, j)]).rjust(w) for i in range(n)))
    return '\n'.join(out)


if __name__ == '__main__':
    text = open(sys.argv[1] if len(sys.argv) > 1 else 'input.txt').read()
    middle, n, cell = solve(text)
    print('grid', n, 'x', n)
    if len(sys.argv) > 2 and sys.argv[2] == '--render':
        print(render(cell, n))
    print('p1', middle)
    ref = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'puzzle_p2.md')
    if os.path.exists(ref):
        x, y = solve_p2(text, open(ref).read())
        print('p2', f'{x},{y}')
    else:
        print('p2 pending')
