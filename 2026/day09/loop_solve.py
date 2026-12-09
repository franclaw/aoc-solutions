#!/usr/bin/env python3
"""Advent of Code 2026 Day 9 Part Two: complete every trace into one loop.

Propagation = arc consistency over the connection rules (ac.ac_pass) plus the
loop rule: if giving a tile some shape would close a circuit of *certain*
connections that does not cover every trace tile, that shape is impossible.
Anything still ambiguous afterwards is resolved by depth-first search using the
same propagation.
"""
import sys

import ac


def certain_adj(nb, masks):
    """Neighbours connected by a connection present in every candidate."""
    out = []
    for idx, m in enumerate(masks):
        ns = []
        if m:
            for d in range(4):
                u = nb[idx][d]
                if (
                    u >= 0
                    and not (m & ~ac.DIR_MASK[d])
                    and not (masks[u] & ~ac.DIR_MASK[ac.OPP[d]])
                ):
                    ns.append(u)
        out.append(ns)
    return out


def label_chains(adj, n, total):
    """Label tiles of every certain-connection chain with (comp, position).

    Returns (comp, pos, problem): problem is None, "short cycle", or "loop".
    """
    comp = [-1] * n
    pos = [0] * n
    cid = 0
    for start in range(n):
        if comp[start] >= 0 or len(adj[start]) > 1:
            continue
        cur, prev, chain = start, -1, [start]
        while True:
            nxt = [u for u in adj[cur] if u != prev]
            if not nxt:
                break
            prev, cur = cur, nxt[0]
            chain.append(cur)
        for p, v in enumerate(chain):
            comp[v] = cid
            pos[v] = p
        cid += 1
    for start in range(n):
        if comp[start] < 0:
            cur, prev, cycle = start, -1, [start]
            comp[start] = cid
            while True:
                nxt = [u for u in adj[cur] if u != prev]
                if not nxt:  # should not happen: unvisited tiles all have degree 2
                    return None, None, "broken chain"
                u = nxt[0]
                if u == start:
                    break
                cycle.append(u)
                comp[u] = cid
                prev, cur = cur, u
            if len(cycle) < total:
                return None, None, "short cycle"
            return None, None, "loop"
    return comp, pos, None


def closes_short_loop(idx, k, nb, adj, comp, pos, total):
    """True if shape k at idx closes a circuit that excludes some trace tile."""
    u1, u2 = (nb[idx][d] for d in ac.DIRS[k])
    for u in (u1, u2):
        if comp[u] == comp[idx] and u not in adj[idx]:
            if abs(pos[u] - pos[idx]) + 1 < total:
                return True
    if (
        comp[u1] == comp[u2]
        and u1 not in adj[idx]
        and u2 not in adj[idx]
        and not (comp[idx] == comp[u1] and min(pos[u1], pos[u2]) < pos[idx] < max(pos[u1], pos[u2]))
    ):
        if abs(pos[u1] - pos[u2]) + 2 < total:
            return True
    return False


def propagate(nb, masks, total):
    """AC + no-short-loop to fixpoint. False means unsatisfiable."""
    n = len(masks)
    while True:
        if not ac.ac_pass(nb, masks):
            return False
        adj = certain_adj(nb, masks)
        comp, pos, problem = label_chains(adj, n, total)
        if problem == "loop":
            return True
        if problem:
            return False
        changed = False
        for idx in range(n):
            m = masks[idx]
            if m == 0 or m & (m - 1) == 0:
                continue
            keep = 0
            for k in range(6):
                if (m >> k) & 1 and not closes_short_loop(idx, k, nb, adj, comp, pos, total):
                    keep |= 1 << k
            if keep != m:
                if keep == 0:
                    return False
                masks[idx] = keep
                changed = True
        if not changed:
            return True


def search(nb, masks, total):
    """Masks of a single-loop completion, or None if there is none."""
    if not propagate(nb, masks, total):
        return None
    best = None
    best_count = 7
    for idx, m in enumerate(masks):
        c = bin(m).count("1")
        if 1 < c < best_count:
            best, best_count = idx, c
    if best is None:
        return masks
    for k in range(6):
        if (masks[best] >> k) & 1:
            trial = list(masks)
            trial[best] = 1 << k
            got = search(nb, trial, total)
            if got is not None:
                return got
    return None


def to_shapes(masks):
    return [ac.ORDER[m.bit_length() - 1] if m else "" for m in masks]


def verify_loop(nb, masks, total):
    """All connections mutual, every trace tile degree 2, exactly one cycle."""
    shape = to_shapes(masks)
    edges = {}
    for idx, ch in enumerate(shape):
        if not ch:
            continue
        k = ac.ORDER.index(ch)
        ns = [nb[idx][d] for d in range(4) if d in ac.DIRS[k]]
        if len(ns) != 2 or any(u < 0 for u in ns):
            return False, f"tile {idx} does not connect twice on the board"
        edges[idx] = ns
    for idx, ns in edges.items():
        for u in ns:
            if idx not in edges[u]:
                return False, f"one-way connection {idx}->{u}"
    start = next(iter(edges))
    seen, cur, prev = set(), start, edges[start][1]
    while True:
        seen.add(cur)
        nxt = [u for u in edges[cur] if u != prev]
        if len(nxt) != 1:
            return False, "loop dead-ends"
        prev, cur = cur, nxt[0]
        if cur == start:
            break
    if len(seen) != total:
        return False, f"loop covers {len(seen)} of {total} trace tiles"
    return True, "single closed loop over every trace tile"


def render(shape, w, n):
    rows = []
    for r in range(0, n, w):
        rows.append("".join(shape[r : r + w]))
    return "\n".join(rows)


def print_time(grid_lines):
    total = 0
    for r, row in enumerate(grid_lines):
        for c, ch in enumerate(row):
            if ch in ac.ORDER:
                total += ac.BASE[ac.ORDER.index(ch)] * (1 + r + 1000 * c)
    return total


def solve(lines):
    h, w, blocked, nb, masks = ac.init(lines)
    total = sum(1 for b in blocked if not b)
    solved = search(nb, masks, total)
    if solved is None:
        raise SystemExit("no single-loop completion found")
    ok, why = verify_loop(nb, solved, total)
    shape = to_shapes(solved)
    for idx, b in enumerate(blocked):
        if b:
            shape[idx] = "#"
    grid = render(shape, w, h * w)
    return grid, print_time(grid.splitlines()), ok, why


def main(argv):
    path = argv[1] if len(argv) > 1 else "input.txt"
    lines = [l for l in open(path).read().splitlines() if l]
    grid, total, ok, why = solve(lines)
    print(grid, file=sys.stderr)
    print(f"verified: {ok} ({why})", file=sys.stderr)
    print(f"p2 {total}")


if __name__ == "__main__":
    main(sys.argv)
