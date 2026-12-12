import solve, heapq, itertools

INF = float("inf")
S = solve.SIDES


def brute(rooms, root, k):
    def expand(grid):
        out = []
        for row in grid:
            blocks = [rooms[ch][1] for ch in row]
            for t in range(len(blocks[0])):
                out.append("".join(b[t] for b in blocks))
        return out
    g = rooms[root][1]
    for _ in range(k - 2):
        g = expand(g)
    out = []
    for row in g:
        blocks = [[rooms[ch][0][t] for ch in row] for t in range(len(rooms[row[0][0]][0]))]
        out.extend("".join(b) for b in blocks)
    full = out
    h, w = len(full), len(full[0])
    dist = {}
    pq = []
    for r in range(h):
        if full[r][0] == ".":
            dist[(r, 0)] = 0
            pq.append((0, r, 0))
    heapq.heapify(pq)
    while pq:
        du, r, c = heapq.heappop(pq)
        if du > dist.get((r, c), INF):
            continue
        if c == w - 1:
            return du
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < h and 0 <= nc < w and full[nr][nc] == "." and du + 1 < dist.get((nr, nc), INF):
                dist[(nr, nc)] = du + 1
                heapq.heappush(pq, (du + 1, nr, nc))
    return INF


def interfaces(rooms, root, k):
    """D for depth k-1 tiles, plus the root row's tile list."""
    D = {name: solve.base_matrix(grid) for name, (grid, _) in rooms.items()}
    for _ in range(1, k):
        D = {name: solve.compose(tmpl, D) for name, (_, tmpl) in rooms.items()}
    return D, rooms[root][1][0]


def col_dp(D, cols):
    """Min left-boundary -> right-boundary cost. cols: tile types per column."""
    osrc = None
    # vertical state = the relative opening row of the current column's right tile
    # For period-1 inputs every tile has exactly one opening per side.
    v = None
    for idx, ch in enumerate(cols):
        Dc = D[ch]
        if idx == 0:
            v = [Dc[solve.WEST][b] for b in S]
        else:
            prev = D[cols[idx - 1]]
            w = [min((v[a] + prev[a][solve.EAST] for a in S if v[a] < INF and prev[a][solve.EAST] < INF), default=INF)
                 for b in S]
            v = [x + 1 + Dc[solve.WEST][b] if x < INF else INF for x, b in zip(w, S)]
    return min(v)


if __name__ == "__main__":
    import sys
    rooms, order = solve.parse(open(sys.argv[1]).read())
    root = order[0]
    k = int(sys.argv[2])
    D, cols = interfaces(rooms, root, k)
    print("model:", col_dp(D, cols))
    if k <= 2:
        print("brute:", brute(rooms, root, k))
