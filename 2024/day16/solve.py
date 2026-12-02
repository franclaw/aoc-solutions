import heapq, sys

DIR = [(0, 1), (1, 0), (0, -1), (-1, 0)]  # E S W N

def parse(text):
    clean = lambda l: ''.join('.' if ch in '<>^vO' else ch for ch in l)
    grid = [list(clean(l)) for l in text.split('\n') if l and set(l) <= set('#.SE<>^vO')]
    return grid

def dijkstra(grid):
    R, C = len(grid), len(grid[0])
    sr, sc = next((r, c) for r in range(R) for c in range(C) if grid[r][c] == 'S')
    dist = {(sr, sc, 0): 0}
    pq = [(0, sr, sc, 0)]
    while pq:
        d, r, c, h = heapq.heappop(pq)
        if d > dist.get((r, c, h), 1 << 60):
            continue
        for nh in ((h - 1) % 4, (h + 1) % 4):
            key = (r, c, nh)
            nd = d + 1000
            if nd < dist.get(key, 1 << 60):
                dist[key] = nd
                heapq.heappush(pq, (nd, r, c, nh))
        dr, dc = DIR[h]
        nr, nc = r + dr, c + dc
        if grid[nr][nc] != '#':
            key = (nr, nc, h)
            nd = d + 1
            if nd < dist.get(key, 1 << 60):
                dist[key] = nd
                heapq.heappush(pq, (nd, nr, nc, h))
    return dist, (sr, sc)

def best_cost(grid, dist):
    R, C = len(grid), len(grid[0])
    cands = [dist[k] for k in dist if grid[k[0]][k[1]] == 'E']
    return min(cands) if cands else None

def p1(grid):
    dist, _ = dijkstra(grid)
    return best_cost(grid, dist)

def p2(grid):
    dist, start = dijkstra(grid)
    D = best_cost(grid, dist)
    R, C = len(grid), len(grid[0])
    goal_states = {k for k in dist if grid[k[0]][k[1]] == 'E' and dist[k] == D}
    # backward over optimal edges
    optimal = set(goal_states)
    frontier = list(goal_states)
    while frontier:
        r, c, h = frontier.pop()
        d = dist[(r, c, h)]
        # reverse of a turn edge
        for ph in ((h - 1) % 4, (h + 1) % 4):
            key = (r, c, ph)
            if dist.get(key) == d - 1000 and key not in optimal:
                optimal.add(key)
                frontier.append(key)
        # reverse of a forward step
        dr, dc = DIR[h]
        key = (r - dr, c - dc, h)
        if dist.get(key) == d - 1 and key not in optimal:
            optimal.add(key)
            frontier.append(key)
    return len({(r, c) for r, c, _ in optimal})

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == '--example':
        grids = []
        cur = []
        clean = lambda l: ''.join('.' if ch in '<>^vO' else ch for ch in l)
        for l in open(sys.argv[2]).read().split('\n'):
            if l and set(l) <= set('#.SE<>^vO'):
                cur.append(list(clean(l)))
            else:
                if len(cur) >= 3:
                    grids.append(cur)
                cur = []
        if len(cur) >= 3:
            grids.append(cur)
        for i, g in enumerate(grids, 1):
            print(f'example {i}: p1={p1(g)}')
        # P2 expectations come from puzzle_p2.md (45 / 64)
        for i, g in enumerate(grids, 1):
            print(f'example {i}: p2={p2(g)}')
    else:
        grid = parse(open('input.txt').read())
        print('p1', p1(grid))
        print('p2', p2(grid))
