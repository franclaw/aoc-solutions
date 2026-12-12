"""Piece-count trajectory probe for day11 p2 (fast inner loop, no counting)."""
import re
import sys
import time

LINE = re.compile(
    r"^acc = (acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$"
)


def parse(path):
    prog = []
    with open(path) as f:
        for raw in f:
            line = raw.strip()
            if not line:
                continue
            m = LINE.match(line)
            if not m:
                raise ValueError(f"unparsed line: {line!r}")
            _outer, a, b, op, thr = m.groups()
            step = ("add", int(a)) if a is not None else ("flip", int(b))
            cond = (op, int(thr)) if op else None
            prog.append((step, cond))
    return prog


NEG = float("-inf")
POS = float("inf")


def step_all(pieces, step, cond):
    kind, v = step
    if cond is None:
        if kind == "add":
            return [(lo, hi, s, c + v) for lo, hi, s, c in pieces]
        return [(lo, hi, -s, v - c) for lo, hi, s, c in pieces]
    op, thr = cond
    out = []
    if op == "<":
        for lo, hi, s, c in pieces:
            x0 = thr - c if s == 1 else c - thr
            # true: x < x0 ; false: x >= x0
            if lo < x0:
                t_hi = x0 if x0 < hi else hi
                if kind == "add":
                    out.append((lo, t_hi, s, c + v))
                else:
                    out.append((lo, t_hi, -s, v - c))
            if x0 < hi:
                f_lo = x0 if x0 > lo else lo
                out.append((f_lo, hi, s, c))
    else:  # op == '>'
        for lo, hi, s, c in pieces:
            x0 = thr - c if s == 1 else c - thr
            # true: x > x0 ; false: x <= x0  (integer boundaries: split at x0+1)
            if x0 + 1 < hi:
                t_lo = x0 + 1 if x0 + 1 > lo else lo
                if kind == "add":
                    out.append((t_lo, hi, s, c + v))
                else:
                    out.append((t_lo, hi, -s, v - c))
            if lo < x0 + 1:
                f_hi = x0 + 1 if x0 + 1 < hi else hi
                out.append((lo, f_hi, s, c))
    out.sort(key=lambda t: (t[0], t[1]))
    merged = []
    last = None
    for lo, hi, s, c in out:
        if last is not None and last[2] == s and last[3] == c and last[1] == lo:
            last[1] = hi
        else:
            last = [lo, hi, s, c]
            merged.append(last)
    return [(m[0], m[1], m[2], m[3]) for m in merged]


def main():
    prog = parse(sys.argv[1])
    pieces = [(NEG, POS, 1, 0)]
    t0 = time.time()
    for k, (step, cond) in enumerate(prog):
        pieces = step_all(pieces, step, cond)
        print(k, len(pieces), round(time.time() - t0, 2), flush=True)


if __name__ == "__main__":
    main()
