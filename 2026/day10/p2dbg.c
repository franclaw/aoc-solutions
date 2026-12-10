// day10 part2 joint automata BFS. Reads grid from argv[1], prints per-region min broadcast length.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <sys/resource.h>

#define MAXR 64
#define MAXC 256

typedef struct { int H, W; char grid[MAXR][MAXC]; } Region;

static Region regions[16];
static int nregions = 0;

static void load_regions(const char *path) {
    FILE *f = fopen(path, "rb");
    if (!f) { perror("open"); exit(1); }
    char line[MAXC + 8];
    Region *cur = NULL; int pendingspace = 1;
    while (fgets(line, sizeof line, f)) {
        int len = strlen(line);
        while (len && (line[len-1]=='\n' || line[len-1]=='\r')) line[--len] = 0;
        if (len == 0) { pendingspace = 1; continue; }
        if (pendingspace) {
            cur = &regions[nregions++]; cur->H = 0; pendingspace = 0;
        }
        strcpy(cur->grid[cur->H++], line);
    }
    fclose(f);
}

// automaton state ids for one robot via subset construction; needs mask as uint64 (small comps only)
typedef struct {
    uint64_t *subsets;     // subset masks by id
    int nsub;
    int cap;
    int *trans;            // nsub*4 next ids
    uint8_t *isgoal;
} Sub;

// open-addressing map mask->id
typedef struct {
    uint64_t *keys; int *vals; size_t cap, mask; size_t size;
} Map;
static void map_init(Map *m, size_t cap) {
    m->cap = 1; while (m->cap < cap) m->cap <<= 1;
    m->mask = m->cap - 1; m->size = 0;
    m->keys = calloc(m->cap, sizeof(uint64_t));
    m->vals = calloc(m->cap, sizeof(int));
}
static void map_free(Map *m){ free(m->keys); free(m->vals); }
static int map_get(Map *m, uint64_t k, int *found) {
    size_t h = (k * 0x9E3779B97F4A7C15ull);
    size_t i = h & m->mask;
    while (m->keys[i] && m->keys[i] != k) i = (i + 1) & m->mask;
    if (!m->keys[i]) { *found = 0; return -1; }
    *found = 1; return m->vals[i];
}
static void map_put(Map *m, uint64_t k, int v) {
    size_t h = (k * 0x9E3779B97F4A7C15ull);
    size_t i = h & m->mask;
    while (m->keys[i] && m->keys[i] != k) i = (i + 1) & m->mask;
    if (!m->keys[i]) { m->keys[i] = k; m->size++; }
    m->vals[i] = v;
}
static void map_maybe_grow(Map *m) {
    if (m->size * 2 < m->cap) return;
    size_t oldcap = m->cap; uint64_t *ok = m->keys; int *ov = m->vals;
    map_init(m, oldcap * 2);
    for (size_t j = 0; j < oldcap; j++) if (ok[j]) map_put(m, ok[j], ov[j]);
    free(ok); free(ov);
}

static Sub build_sub(int *mv, int ncells, int start, int shelter) {
    Sub s;
    int caps = ncells < 64 ? (1 << 18) : 4096;
    s.subsets = malloc(sizeof(uint64_t) * caps); s.cap = caps;
    s.trans = malloc(sizeof(int) * caps * 4);
    s.nsub = 0;
    static Map mp;
    map_init(&mp, 4096);
    int *queue = malloc(sizeof(int) * caps);
    int qh = 0, qt = 0;
    int id0 = s.nsub++;
    s.subsets[id0] = 1ull << start;
    map_put(&mp, s.subsets[id0], id0);
    queue[qt++] = id0;
    while (qh < qt) {
        int sid = queue[qh++];
        uint64_t m = s.subsets[sid];
        for (int d = 0; d < 4; d++) {
            uint64_t out = 0, x = m;
            while (x) {
                int u = __builtin_ctzll(x); x &= x - 1;
                out |= 1ull << mv[u * 4 + d];
            }
            int found; int nid = map_get(&mp, out, &found);
            if (!found) {
                if (s.nsub == s.cap) {
                    s.cap *= 2;
                    s.subsets = realloc(s.subsets, sizeof(uint64_t)*s.cap);
                    s.trans = realloc(s.trans, sizeof(int)*s.cap*4);
                    queue = realloc(queue, sizeof(int)*s.cap);
                }
                nid = s.nsub++;
                s.subsets[nid] = out;
                map_put(&mp, out, nid);
                queue[qt++] = nid;
            }
            s.trans[sid * 4 + d] = nid;
        }
    }
    { char nm[256]; static int dumpi=0; snprintf(nm,sizeof nm,"%s%d.txt", getenv("SUBOUT")?getenv("SUBOUT"):"sub.txt", dumpi++); FILE*sf=fopen(nm,"w"); for(int i2=0;i2<s.nsub;i2++){ fprintf(sf,"%d:",i2); for(int d=0;d<4;d++) fprintf(sf," %d", s.trans[i2*4+d]); fprintf(sf," | mask %llx\n",(unsigned long long)s.subsets[i2]); } fclose(sf); }
    s.isgoal = calloc(s.nsub, 1);
    for (int i = 0; i < s.nsub; i++)
        if (s.subsets[i] & (1ull << shelter)) s.isgoal[i] = 1;
    free(queue); map_free(&mp); (void)ncells;
    return s;
}

static int solve_subsets(int k, Sub *subs, int *starts) {
    // pack with 5-bit fields (nsub < 32) if possible, else radix mult with bitset visited
    // use radix packing into uint64 with bitset visited when total <= 2^34
    uint64_t radices[MAXR]; uint64_t total = 1;
    for (int i = 0; i < k; i++) {
        radices[i] = total;
        if (total > (uint64_t)subs[i].nsub * 4ull && total > (1ull<<60)) { total = UINT64_MAX; break; }
        total *= (uint64_t)subs[i].nsub;
    }
    if (total == UINT64_MAX || total > (1ull<<36)) {
        fprintf(stderr, "subset space too big\n"); exit(2);
    }
    uint8_t *seen = calloc((total + 7) / 8, 1);
    uint64_t *curq = malloc(sizeof(uint64_t) * total);
    uint64_t *nxtq = malloc(sizeof(uint64_t) * total);
    // goal test
    #define ISGOBLE(p) ({ int ok = 1; uint64_t pp = (p); for (int i = 0; i < k; i++) { uint64_t id = (pp / radices[i]) % (uint64_t)subs[i].nsub; if (!subs[i].isgoal[id]) { ok = 0; break; } } ok; })
    uint64_t sp = 0;
    for (int i = 0; i < k; i++) sp += radices[i] * (uint64_t)starts[i];
    if (ISGOBLE(sp)) { free(seen); free(curq); free(nxtq); return 0; }
    seen[sp >> 3] |= 1ull << (sp & 7);
    size_t curn = 1; curq[0] = sp;
    int depth = 0;
    while (curn) {
        depth++;
        size_t ntxn = 0;
        for (size_t qi = 0; qi < curn; qi++) {
            uint64_t p = curq[qi];
            // decode ids
            uint64_t ids[MAXR];
            for (int i = 0; i < k; i++) ids[i] = (p / radices[i]) % (uint64_t)subs[i].nsub;
            for (int d = 0; d < 4; d++) {
                uint64_t np = 0; int goal = 1;
                for (int i = 0; i < k; i++) {
                    uint64_t nid = (uint64_t)subs[i].trans[ids[i] * 4 + d];
                    np += radices[i] * nid;
                }
                if (seen[np >> 3] & (1ull << (np & 7))) continue;
                seen[np >> 3] |= 1ull << (np & 7);
                // goal
                for (int i = 0; i < k; i++) if (!subs[i].isgoal[(np / radices[i]) % (uint64_t)subs[i].nsub]) { goal = 0; break; }
                if (goal) { free(seen); free(curq); free(nxtq); return depth; }
                nxtq[ntxn++] = np;
            }
        }
        { uint64_t *t = curq; curq = nxtq; nxtq = t; curn = ntxn; }
    }
    fprintf(stderr, "unreachable\n"); exit(3);
}

// joint tuple BFS with uint64 hash set (for multi-robot components)
static int solve_tuples(int ncells, int *mv, int k, int *starts, int *shelters, int nsh) {
    uint64_t radices[MAXR]; uint64_t total = 1;
    for (int i = 0; i < k; i++) { radices[i] = total; total *= (uint64_t)ncells; }
    Map vis; map_init(&vis, 1 << 16);
    size_t qcap = 1 << 20;
    uint64_t *curq = malloc(sizeof(uint64_t) * qcap), *nxtq = malloc(sizeof(uint64_t) * qcap);
    size_t nqcap = qcap;
    uint64_t sp = 0;
    for (int i = 0; i < k; i++) sp += radices[i] * (uint64_t)starts[i];
    int f;
    if (map_get(&vis, sp, &f) && f == -1) ; // noop
    map_put(&vis, sp, 0);
    size_t curn = 1; curq[0] = sp;
    int depth = 0;
    while (curn) {
        depth++;
        size_t ntxn = 0;
        for (size_t qi = 0; qi < curn; qi++) {
            uint64_t p = curq[qi];
            uint64_t pos[MAXR];
            for (int i = 0; i < k; i++) pos[i] = (p / radices[i]) % (uint64_t)ncells;
            for (int d = 0; d < 4; d++) {
                uint64_t np = 0;
                for (int i = 0; i < k; i++) np += radices[i] * (uint64_t)mv[pos[i] * 4 + d];
                map_maybe_grow(&vis);
                int found; int had = map_get(&vis, np, &found);
                (void)had;
                if (found) continue;
                map_put(&vis, np, 0);
                // goal: positions all distinct shelters
                int goal = 1;
                for (int i = 0; i < k; i++) {
                    int issh = 0;
                    for (int j = 0; j < nsh; j++) if (shelters[j] == (int)((np / radices[i]) % (uint64_t)ncells)) issh = 1;
                    if (!issh) { goal = 0; break; }
                }
                if (goal && k <= 8) {
                    // distinctness
                    uint64_t pp[MAXR];
                    for (int i = 0; i < k; i++) pp[i] = (np / radices[i]) % (uint64_t)ncells;
                    for (int i = 0; i < k && goal; i++)
                        for (int j = i + 1; j < k; j++) if (pp[i] == pp[j]) { goal = 0; break; }
                } else if (goal) {
                    goal = 0; // shouldn't happen
                }
                if (goal) { free(curq); free(nxtq); map_free(&vis); return depth; }
                if (ntxn == nqcap) {
                    nqcap *= 2;
                    curq = realloc(curq, sizeof(uint64_t)*nqcap);
                    nxtq = realloc(nxtq, sizeof(uint64_t)*nqcap);
                }
                nxtq[ntxn++] = np;
            }
        }
        { uint64_t *t = curq; curq = nxtq; nxtq = t; curn = ntxn; }
    }
    fprintf(stderr, "unreachable\n"); exit(3);
}

int main(int argc, char **argv) {
    struct rlimit rl = { .rlim_cur = (rlim_t)12 << 30, .rlim_max = (rlim_t)12 << 30 };
    setrlimit(RLIMIT_AS, &rl);
    if (argc < 2) { fprintf(stderr, "usage: p2solve gridfile\n"); return 1; }
    load_regions(argv[1]);
    for (int ri = 0; ri < nregions; ri++) {
        Region *R = &regions[ri];
        int W = 0;
        for (int r = 0; r < R->H; r++) { int l = strlen(R->grid[r]); if (l > W) W = l; }
        R->W = W;
        int idx[MAXR][MAXC];
        int ncells = 0;
        for (int r = 0; r < R->H; r++)
            for (int c = 0; c < R->W; c++)
                idx[r][c] = (R->grid[r][c] == '#') ? -1 : ncells++;
        int *mv = malloc(sizeof(int) * ncells * 4);
        int robots[MAXR], nrob = 0, shelters[MAXR], nsh = 0;
        for (int r = 0; r < R->H; r++)
            for (int c = 0; c < R->W; c++) {
                if (idx[r][c] < 0) continue;
                int id = idx[r][c];
                mv[id*4+0] = (r > 0 && idx[r-1][c] >= 0) ? idx[r-1][c] : id;
                mv[id*4+1] = (r+1 < R->H && idx[r+1][c] >= 0) ? idx[r+1][c] : id;
                mv[id*4+2] = (c > 0 && idx[r][c-1] >= 0) ? idx[r][c-1] : id;
                mv[id*4+3] = (c+1 < R->W && idx[r][c+1] >= 0) ? idx[r][c+1] : id;
                if (R->grid[r][c] == '@') robots[nrob++] = id;
                if (R->grid[r][c] == 'S') shelters[nsh++] = id;
            }
        { for(int r=0;r<R->H;r++){ for(int c=0;c<W;c++) fputc(R->grid[r][c]?R->grid[r][c]:'?',stderr); fputc('\n',stderr);} }
        { FILE*mf=fopen("mv_c.txt","w"); for(int i=0;i<ncells;i++) fprintf(mf,"%d: %d %d %d %d\n", i, mv[i*4],mv[i*4+1],mv[i*4+2],mv[i*4+3]); fclose(mf); }
        // components + sizes
        int comp[MAXR*MAXC]; for (int i = 0; i < ncells; i++) comp[i] = -1;
        int compsize[4096]; int ncomp = 0;
        for (int s0 = 0; s0 < ncells; s0++) {
            if (comp[s0] >= 0) continue;
            int cid = ncomp++; compsize[cid] = 0;
            int *q = malloc(sizeof(int)*ncells); int qh=0, qt=0;
            comp[s0]=cid; q[qt++]=s0;
            while(qh<qt){ int u=q[qh++]; compsize[cid]++;
                for(int d=0;d<4;d++){int v=mv[u*4+d]; if(comp[v]<0){comp[v]=cid;q[qt++]=v;}} }
            free(q);
        }
        { for(int i=0;i<ncomp;i++) fprintf(stderr,"comp %d size %d\n", i, compsize[i]);
          for(int i=0;i<nrob;i++) fprintf(stderr,"rob %d cell %d comp %d\n", i, robots[i], comp[robots[i]]); }
        int robpercomp[4096]; for (int i = 0; i < ncomp; i++) robpercomp[i] = 0;
        for (int i = 0; i < nrob; i++) robpercomp[comp[robots[i]]]++;
        int alone = 1;
        for (int i = 0; i < ncomp; i++) if (robpercomp[i] > 1) alone = 0;
        int ans;
        if (alone) {
            // subset mode needs component size <= 64 (uint64 masks)
            int small = 1;
            for (int i = 0; i < ncomp; i++) if (compsize[i] > 64) small = 0;
            if (small) {
                Sub subs[MAXR]; int starts[MAXR];
                // each robot: its shelter = the unique shelter in its component
                for (int i = 0; i < nrob; i++) {
                    int cid = comp[robots[i]];
                    int sh = -1;
                    for (int j = 0; j < nsh; j++) if (comp[shelters[j]] == cid) sh = shelters[j];
                    starts[i] = i; // placeholder
                    fprintf(stderr,"build_sub start=%d shelter=%d\n", robots[i], sh);
                    subs[i] = build_sub(mv, ncells, robots[i], sh);
                    starts[i] = 0;
                }
                for(int i=0;i<nrob;i++) fprintf(stderr,"sub %d nsub=%d\n", i, subs[i].nsub);
 ans = solve_subsets(nrob, subs, starts);
            } else {
                fprintf(stderr, "mixed big components unsupported\n"); return 2;
            }
        } else {
            ans = solve_tuples(ncells, mv, nrob, robots, shelters, nsh);
        }
        printf("%d\n", ans);
        free(mv);
    }
    return 0;
}
