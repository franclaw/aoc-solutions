import re
import sys

LINE = re.compile(
    r"^acc = (acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$"
)

NEG = float("-inf")
POS = float("inf")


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


def apply_step(step, acc):
    kind, v = step
    return acc + v if kind == "add" else v - acc


def run(prog, acc):
    for step, cond in prog:
        if cond:
            op, thr = cond
            if (op == "<" and not acc < thr) or (op == ">" and not acc > thr):
                continue
        acc = apply_step(step, acc)
    return acc


def apply_instr(pieces, step, cond):
    """One instruction applied to a partition of the reals into half-open
    intervals [lo, hi) with affine maps s*x + c (s = +-1).

    All breakpoints stay integral: every affine piece has integer coefficients
    and slope +-1, so condition boundaries acc == thr solve to integer x.
    At an integer boundary the strict condition is FALSE (acc == thr), so the
    boundary point belongs to the un-applied (skipped) branch.
    """
    kind, v = step
    out = []
    for lo, hi, s, c in pieces:
        if cond is None:
            ns, nc = (s, c + v) if kind == "add" else (-s, v - c)
            out.append((lo, hi, ns, nc))
            continue
        op, thr = cond
        x0 = thr - c if s == 1 else c - thr  # where s*x + c == thr
        if (s == 1 and op == "<") or (s == -1 and op == ">"):
            # condition true for x < x0, false for x >= x0
            t_lo, t_hi, f_lo, f_hi = lo, min(x0, hi), max(x0, lo), hi
        else:
            # condition true for x > x0, false for x <= x0
            t_lo, t_hi, f_lo, f_hi = max(x0 + 1, lo), hi, lo, min(x0 + 1, hi)
        if t_lo < t_hi:
            ns, nc = (s, c + v) if kind == "add" else (-s, v - c)
            out.append((t_lo, t_hi, ns, nc))
        if f_lo < f_hi:
            out.append((f_lo, f_hi, s, c))
    out.sort(key=lambda t: (NEG if t[0] == NEG else t[0],
                            POS if t[1] == POS else t[1]))
    # merge adjacent pieces with identical affine formula
    merged = []
    for lo, hi, s, c in out:
        if merged and merged[-1][2:] == (s, c) and merged[-1][1] == lo:
            merged[-1][1] = hi
        else:
            merged.append([lo, hi, s, c])
    return [tuple(m) for m in merged]


def solve_count(prog, target):
    """Exact number of integer starting accs that end at target.

    Each interval piece is affine with slope +-1, so it contributes exactly
    one candidate integer; pieces are disjoint, so the count is exact.
    """
    pieces = [(NEG, POS, 1, 0)]
    for step, cond in prog:
        pieces = apply_instr(pieces, step, cond)
    count = 0
    sols = []
    for lo, hi, s, c in pieces:
        x = s * (target - c)  # solve s*x + c = target (always an integer)
        if (lo == NEG or lo <= x) and (x < hi):
            count += 1
            sols.append(x)
    return count, sols


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    prog = parse(path)
    p1 = run(prog, 2026)
    print(f"p1 {p1}")
    cnt, sols = solve_count(prog, 2026)
    print(f"p2 {cnt}")
    if "-v" in sys.argv:
        print(",".join(str(v) for v in sols))


if __name__ == "__main__":
    main()
