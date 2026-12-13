"""Randomised cross-validation: pruned hierarchical model (hier_d) vs brute-force
cell BFS on fully materialised random maps. Finds counterexamples if the pruning
is ever unsound."""
import random
import sys

import core
import hier_d
from hier import NORTH, EAST, SOUTH, WEST


def rand_room(rng, m):
    mid = m // 2
    g = [[rng.choice("#.") for _ in range(m)] for _ in range(m)]
    for r in range(m):
        g[r][0] = "#"
        g[r][m - 1] = "#"
    for c in range(m):
        g[0][c] = "#"
        g[m - 1][c] = "#"
    g[0][mid] = "."
    g[m - 1][mid] = "."
    g[mid][0] = "."
    g[mid][m - 1] = "."
    # make sure the openings can actually be used sometimes: connect them a bit
    if rng.random() < 0.7:
        g[mid][rng.randrange(1, m - 1)] = "."
        g[rng.randrange(1, m - 1)][mid] = "."
    return g


def to_text(rooms, order):
    out = []
    for r in order:
        out.append(f'Room "{r}":\n\n')
        out.append("\n".join("".join(row) for row in rooms[r][1]) + "\n\n")
        out.append("\n".join("".join(row) for row in rooms[r][0]) + "\n\n")
    return "".join(out)


def main(trials=200, m=3, ntypes=2, level=4, seed=1):
    rng = random.Random(seed)
    letters = "abc"[:ntypes]
    bad = 0
    for it in range(trials):
        rooms = {}
        for t in letters:
            grid = rand_room(rng, m)
            tmpl = [[rng.choice(letters) for _ in range(m)] for _ in range(m)]
            rooms[t] = (grid, tmpl)
        text = to_text(rooms, list(letters))
        open("/tmp/rand.txt", "w").write(text)
        # model answer
        tbl = hier_d.build("/tmp/rand.txt", level, quiet=True)
        root = letters[0]
        best, dist = None, tbl[root][1]
        for (a, b), d in dist.items():
            if a // (1 << 48) == WEST and b // (1 << 48) == EAST:
                if best is None or d < best:
                    best = d
        # brute answer
        r2, order2 = core.parse(text)
        names = core.name_grid(r2, root, level)
        fl = core.floor_map(r2, level, names)
        got = core.bfs_answer(fl)
        got = None if got is None else int(got)
        if best != got:
            bad += 1
            print(f"MISMATCH trial {it}: model={best} brute={got}")
            print(text)
            if bad >= 3:
                return bad
    print(f"trials={trials} mismatches={bad}")
    return bad


if __name__ == "__main__":
    trials = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    m = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    nt = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    lv = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    seed = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    print(f"m={m} types={nt} level={lv}")
    main(trials, m=m, ntypes=nt, level=lv, seed=seed)
