#!/usr/bin/env python3
"""AoC 2025 Day 11 Part 1: count distinct paths from 'you' to 'out'."""
import sys
from functools import lru_cache

def load_graph(path):
    g = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            name, _, rest = line.partition(":")
            g[name.strip()] = rest.split()
    return g

def count_paths(g):
    @lru_cache(maxsize=None)
    def n(dev):
        if dev == "out":
            return 1
        return sum(n(d) for d in g.get(dev, []))
    return n("you")

EXAMPLE = """aaa: you hhh
you: bbb ccc
bbb: ddd eee
ccc: ddd eee fff
ddd: ggg
eee: out
fff: out
ggg: out
hhh: ccc fff iii
iii: out"""

def main():
    import io, tempfile, os
    # Validate on example
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as tf:
        tf.write(EXAMPLE)
        ex = tf.name
    eg = load_graph(ex)
    ex_ans = count_paths(eg)
    os.unlink(ex)
    ok = ex_ans == 5
    print(f"example check: got {ex_ans}, expected 5 -> {'PASS' if ok else 'FAIL'}", file=sys.stderr)
    if not ok:
        sys.exit(1)
    g = load_graph(sys.argv[1] if len(sys.argv) > 1 else "input.txt")
    print(count_paths(g))

if __name__ == "__main__":
    main()
