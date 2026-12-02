"""2024 Day 14 Part 2 — find the Christmas-tree moment.

No example exists for this part; the puzzle only promises that "very rarely,
most of the robots arrange into a picture of a Christmas tree". Strategy:
1. The system is periodic with period P = lcm(lcm over y-axes, lcm over x-axes)
   where one axis period is W/gcd(W,|vy|). Scan t in [1, P) (cap 10^7).
2. Score frames by tree-likeness: bounding box compact AND filled densely AND
   wide at top narrowing to a trunk. Print the best candidates and render them.
"""
import math, re, sys
from collections import Counter

def parse(text):
    bots = []
    for m in re.finditer(r'p=(-?\d+),(-?\d+) v=(-?\d+),(-?\d+)', text):
        px, py, vx, vy = map(int, m.groups())
        bots.append((px, py, vx, vy))
    return bots

def axis_period(L, v):
    g = math.gcd(L, abs(v))
    return L // g

def lcm(a, b):
    return a * b // math.gcd(a, b)

def frame_period(bots, W, H):
    # every axis period divides lcm(all periods), so all robots realign there
    p = 1
    for _, _, vx, vy in bots:
        p = lcm(p, axis_period(W, vx))
        p = lcm(p, axis_period(H, vy))
    return p

def positions(bots, W, H, t):
    return [((px + vx * t) % W, (py + vy * t) % H) for px, py, vx, vy in bots]

def tree_score(pos, W, H):
    """Heuristic: want a dense, tall isoceles silhouette. Score = columns-width
    penalty + per-row width monotonicity + fill density. Returns float or None."""
    pts = set(pos)
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    w = x1 - x0 + 1
    h = y1 - y0 + 1
    if h < 10 or w > 60:  # a tree should be tall and narrow
        return None
    area = w * h
    if area > 6000:
        return None
    fill = len(pts) / area
    if fill < 0.35:
        return None
    widths = []
    for y in range(y0, y1 + 1):
        row = [x for x in range(x0, x1 + 1) if (x, y) in pts]
        widths.append(len(row))
    if not widths:
        return None
    # narrowing: count rows where width decreases vs row above
    narrows = sum(1 for a, b in zip(widths, widths[1:]) if b < a)
    frac_narrow = narrows / max(1, len(widths) - 1)
    return fill * 1000 + frac_narrow * 1000 + h

def render(pos, W, H):
    pts = set(pos)
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    lines = []
    for y in range(y0, y1 + 1):
        lines.append(''.join('#' if (x, y) in pts else '.' for x in range(x0, x1 + 1)))
    return '\n'.join(lines)

def main():
    W, H = map(int, sys.argv[1:3])
    bots = parse(open(sys.argv[3]).read())
    P = frame_period(bots, W, H)
    print(f'{len(bots)} bots, {W}x{H}, frame period {P}', flush=True)
    if P > 10_000_000:
        print('period too large for full scan; capping at 10M', flush=True)
        P = 10_000_000
    best = []
    for t in range(1, P + 1):
        pos = positions(bots, W, H, t)
        s = tree_score(pos, W, H)
        if s is None:
            continue
        best.append((s, t))
        if len(best) > 40:
            best.sort(reverse=True)
            best.pop()
    best.sort(reverse=True)
    for s, t in best[:12]:
        print(f'--- t={t} score={s:.1f}')
    if best:
        s, t = best[0]
        print(f'BEST t={t}:')
        print(render(positions(bots, W, H, t), W, H))

if __name__ == '__main__':
    main()
