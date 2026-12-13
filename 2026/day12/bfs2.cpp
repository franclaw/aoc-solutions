// Multi-source BFS: stdin = flat map of '#'/'.' with W rows x H cols (row-major).
// Sources = '.' cells in column 0; answer = min distance to any '.' in last column.
#include <cstdio>
#include <vector>
#include <queue>
int main(int argc, char** argv) {
    int W = atoi(argv[1]), H = atoi(argv[2]);
    long long n = (long long)W * H;
    std::vector<char> open(n);
    {
        long long i = 0; int ch;
        while ((ch = getchar_unlocked()) != EOF)
            if (ch == '#' || ch == '.') open[i++] = (ch == '.');
        if (i != n) { fprintf(stderr, "size mismatch %lld\n", i); return 2; }
    }
    std::vector<int> dist(n, -1);
    std::queue<long long> q;
    for (int r = 0; r < H; ++r) if (open[(long long)r * W]) { dist[(long long)r * W] = 0; q.push((long long)r * W); }
    while (!q.empty()) {
        long long p = q.front(); q.pop();
        int r = p / W, c = p % (long long)W, d = dist[p];
        if (c == W - 1) { printf("%d\n", d); return 0; }
        const int dr[4] = {1,-1,0,0}, dc[4] = {0,0,1,-1};
        for (int k = 0; k < 4; ++k) {
            int nr = r + dr[k], nc = c + dc[k];
            if (nr < 0 || nr >= H || nc < 0 || nc >= W) continue;
            long long q2 = (long long)nr * W + nc;
            if (open[q2] && dist[q2] == -1) { dist[q2] = d + 1; q.push(q2); }
        }
    }
    printf("-1\n");
    return 0;
}
