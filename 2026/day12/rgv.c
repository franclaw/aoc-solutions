/* rg.c - exact room-port-graph shortest path (left column -> right column) for
 * a level-L day-12 map, using Dial's bucket queue (all edge weights <= C).
 *
 * usage: rg casefile [maxdist]         (prints answer or NO_PATH)
 * see dumpcase.py for the file format. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

#define WEST 3
#define NORTH 0
#define SOUTH 2
#define EAST 1

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: rg casefile\n"); return 2; }
    FILE *f = fopen(argv[1], "rb");
    if (!f) { perror("open"); return 2; }
    int32_t N, ntypes, C;
    if (fread(&N, 4, 1, f) != 1 || fread(&ntypes, 4, 1, f) != 1 || fread(&C, 4, 1, f) != 1) {
        fprintf(stderr, "bad header\n"); return 2; }
    if (C < 1) C = 1;
    unsigned char tidx[256];
    for (int i = 0; i < 256; i++) tidx[i] = 255;
    int32_t (*D0)[4][4] = malloc(sizeof(*D0) * ntypes);
    for (int t = 0; t < ntypes; t++) {
        unsigned char id;
        if (fread(&id, 1, 1, f) != 1) { fprintf(stderr, "bad type\n"); return 2; }
        tidx[id] = (unsigned char)t;
        if (fread(&D0[t][0][0], 4, 16, f) != 16) { fprintf(stderr, "bad d0\n"); return 2; }
    }
    uint64_t nrooms = (uint64_t)N * (uint64_t)N;
    unsigned char *grid = malloc(nrooms);
    if (fread(grid, 1, nrooms, f) != nrooms) { fprintf(stderr, "bad grid\n"); return 2; }
    fclose(f);

    uint64_t nnodes = nrooms * 4;
    int64_t *dist = malloc(sizeof(int64_t) * nnodes);
    int32_t *nxt = malloc(sizeof(int32_t) * nnodes);
    if (!dist || !nxt) { fprintf(stderr, "oom\n"); return 3; }
    for (uint64_t i = 0; i < nnodes; i++) dist[i] = -1;
    int B = C + 1;
    int32_t *head = malloc(sizeof(int32_t) * B);
    int32_t *tail = malloc(sizeof(int32_t) * B);
    for (int b = 0; b < B; b++) head[b] = tail[b] = -1;
    long long pending = 0;

    /* sources: NORTH port of every room in row 0 (vertical mode) */
    for (int64_t c = 0; c < N; c++) {
        uint32_t node = (uint32_t)(c) * 4 + NORTH;
        dist[node] = 0;
        int b = 0;
        if (head[b] < 0) head[b] = tail[b] = node; else { nxt[tail[b]] = node; tail[b] = node; }
        nxt[node] = -1;
        pending++;
    }

    const int dr[4] = {-1, 0, 1, 0}, dc[4] = {0, 1, 0, -1};
    const int opp[4] = {2, 3, 0, 1};
    uint64_t d = 0, scanned = 0, settled = 0;
    while (pending > 0) {
        int b = (int)(d % (uint64_t)B);
        if (head[b] < 0) { d++; scanned++; continue; }
        uint32_t node = (uint32_t)head[b];
        head[b] = nxt[node];
        if (head[b] < 0) tail[b] = -1;
        pending--;
        int64_t du = dist[node];
        if (du != (int64_t)d) {           /* stale or not-yet-due: requeue */
            if (du >= 0) {
                int b2 = (int)(du % (uint64_t)B);
                if (head[b2] < 0) head[b2] = tail[b2] = node; else { nxt[tail[b2]] = node; tail[b2] = node; }
                nxt[node] = -1;
                pending++;
            }
            continue;
        }
        settled++;
        uint32_t room = node >> 2;
        int s = (int)(node & 3);
        int64_t r = room / N, c = room % N;
        if (r == N - 1 && s == SOUTH) {
            printf("ANSWER %lld\nsettled %llu scanned %llu\n", (long long)du,
                   (unsigned long long)settled, (unsigned long long)scanned);
            return 0;
        }
        int t = tidx[grid[room]];
        int64_t nd;
        for (int b2 = 0; b2 < 4; b2++) {
            int w = D0[t][s][b2];
            if (w < 0) continue;
            nd = du + w;
            uint32_t y = room * 4 + b2;
            if (dist[y] < 0 || nd < dist[y]) {
                dist[y] = nd;
                int bk = (int)(nd % (uint64_t)B);
                if (head[bk] < 0) head[bk] = tail[bk] = y; else { nxt[tail[bk]] = y; tail[bk] = y; }
                nxt[y] = -1;
                pending++;
            }
        }
        int64_t r2 = r + dr[s], c2 = c + dc[s];
        if (r2 >= 0 && r2 < N && c2 >= 0 && c2 < N) {
            nd = du + 1;
            uint32_t y = (uint32_t)(r2 * N + c2) * 4 + opp[s];
            if (dist[y] < 0 || nd < dist[y]) {
                dist[y] = nd;
                int bk = (int)(nd % (uint64_t)B);
                if (head[bk] < 0) head[bk] = tail[bk] = y; else { nxt[tail[bk]] = y; tail[bk] = y; }
                nxt[y] = -1;
                pending++;
            }
        }
    }
    printf("NO_PATH\nsettled %llu scanned %llu\n", (unsigned long long)settled,
           (unsigned long long)scanned);
    return 1;
}
