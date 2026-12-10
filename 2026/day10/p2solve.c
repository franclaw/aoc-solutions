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
    s.isgoal = calloc(s.nsub, 1);
    for (int i = 0; i < s.nsub; i++)
        if (s.subsets[i] & (1ull << shelter)) s.isgoal[i] = 1;
    free(queue); map_free(&mp); (void)ncells;
    return s;
}


// 128-bit mask subset construction for components up to 128 cells
typedef struct { uint64_t lo, hi; } M128;
typedef struct {
    M128 *subsets; int nsub; int cap;
    int *trans; uint8_t *isgoal;
} WSub;
typedef struct { M128 *keys; int *vals; size_t cap, mask, size; } WMap;
static void wmap_init(WMap *m, size_t cap){
    m->cap=1; while(m->cap<cap) m->cap<<=1; m->mask=m->cap-1; m->size=0;
    m->keys=calloc(m->cap,sizeof(M128)); m->vals=calloc(m->cap,sizeof(int));
}
static void wmap_free(WMap*m){ free(m->keys); free(m->vals); }
static uint64_t m128_hash(M128 k){ uint64_t h=k.lo*0x9E3779B97F4A7C15ull ^ (k.hi+0x165667B19E3779F9ull)*0xC2B2AE3D27D4EB4Full; h^=h>>31; h*=0x94D049BB133111EBull; return h^=h>>29; }
static int wmap_get(WMap *m, M128 k, int *found){
    size_t i=m128_hash(k)&m->mask;
    while((m->keys[i].lo|m->keys[i].hi) && (m->keys[i].lo!=k.lo||m->keys[i].hi!=k.hi)) i=(i+1)&m->mask;
    if(!(m->keys[i].lo|m->keys[i].hi)){*found=0;return -1;} *found=1; return m->vals[i];
}
static void wmap_put(WMap*m, M128 k, int v){
    size_t i=m128_hash(k)&m->mask;
    while((m->keys[i].lo|m->keys[i].hi)&&(m->keys[i].lo!=k.lo||m->keys[i].hi!=k.hi)) i=(i+1)&m->mask;
    if(!(m->keys[i].lo|m->keys[i].hi)){m->keys[i]=k;m->size++;} m->vals[i]=v;
}
static void wmap_grow(WMap*m){
    if(m->size*2<m->cap) return;
    size_t oc=m->cap; M128*ok=m->keys; int*ov=m->vals;
    wmap_init(m,oc*2);
    for(size_t j=0;j<oc;j++) if(ok[j].lo|ok[j].hi) wmap_put(m,ok[j],ov[j]);
    free(ok); free(ov);
}
static WSub build_wsub(int *mv, int start, int shelter, int sz){
    WSub s; int caps=4096;
    s.subsets=malloc(sizeof(M128)*caps); s.trans=malloc(sizeof(int)*caps*4); s.nsub=0; s.cap=caps;
    WMap mp; wmap_init(&mp,4096);
    int *queue=malloc(sizeof(int)*caps); int qh=0,qt=0;
    M128 s0={0,0}; if(start<64) s0.lo=1ull<<start; else s0.hi=1ull<<(start-64);
    s.subsets[0]=s0; wmap_put(&mp,s0,0); s.nsub=1; queue[qt++]=0;
    while(qh<qt){
        int sid=queue[qh++]; M128 m=s.subsets[sid];
        for(int d=0;d<4;d++){
            M128 out={0,0};
            uint64_t x=m.lo;
            while(x){int u=__builtin_ctzll(x);x&=x-1;int v=mv[u*4+d]; if(v<64)out.lo|=1ull<<v; else out.hi|=1ull<<(v-64);}
            x=m.hi;
            while(x){int u=__builtin_ctzll(x)+64;x&=x-1;int v=mv[u*4+d]; if(v<64)out.lo|=1ull<<v; else out.hi|=1ull<<(v-64);}
            int found; int nid=wmap_get(&mp,out,&found);
            if(!found){
                if(s.nsub==s.cap){s.cap*=2; s.subsets=realloc(s.subsets,sizeof(M128)*s.cap); s.trans=realloc(s.trans,sizeof(int)*s.cap*4); queue=realloc(queue,sizeof(int)*s.cap);}
                nid=s.nsub++; s.subsets[nid]=out; wmap_put(&mp,out,nid); queue[qt++]=nid;
            }
            s.trans[sid*4+d]=nid;
        }
    }
    s.isgoal=calloc(s.nsub,1);
    for(int i=0;i<s.nsub;i++){ M128 g={0,0}; if(shelter<64)g.lo=1ull<<shelter; else g.hi=1ull<<(shelter-64);
        if((s.subsets[i].lo&g.lo)|(s.subsets[i].hi&g.hi)) s.isgoal[i]=1; }
    free(queue); wmap_free(&mp); (void)sz;
    return s;
}

static int solve_subsets(int k, WSub *subs, int *starts) {
    // pack with 5-bit fields (nsub < 32) if possible, else radix mult with bitset visited
    // use radix packing into uint64 with bitset visited when total <= 2^34
    uint64_t radices[MAXR]; uint64_t total = 1;
    for (int i = 0; i < k; i++) {
        radices[i] = total;
        if (total > (uint64_t)UINT64_MAX / (uint64_t)subs[i].nsub) { total = UINT64_MAX; break; }
        total *= (uint64_t)subs[i].nsub;
    }
    fprintf(stderr, "k=%d nsub: ", k); for (int i=0;i<k;i++) fprintf(stderr,"%d ", subs[i].nsub); fprintf(stderr," total=%llu\n",(unsigned long long)total);
    int dense = (total != UINT64_MAX && total <= (1ull<<42));
    uint64_t *seen = NULL; Map seenmap; map_init(&seenmap, 1<<16);
    if (dense) seen = calloc((total + 63) / 64, 8);
    size_t qcap = 1ull << 16;
    uint64_t *curq = malloc(sizeof(uint64_t) * qcap);
    uint64_t *nxtq = malloc(sizeof(uint64_t) * qcap);
    size_t nqcap = qcap;
    uint64_t sp = 0;
    for (int i = 0; i < k; i++) sp += radices[i] * (uint64_t)starts[i];
    int isgoal_state(uint64_t pp) {
        for (int i = 0; i < k; i++) {
            uint64_t id = (pp / radices[i]) % (uint64_t)subs[i].nsub;
            if (!subs[i].isgoal[id]) return 0;
        }
        return 1;
    }
    if (isgoal_state(sp)) return 0;
    if (dense) seen[sp >> 6] |= 1ull << (sp & 63); else map_put(&seenmap, sp, 0);
    size_t curn = 1; curq[0] = sp;
    int depth = 0;
    while (curn) {
        depth++;
        size_t ntxn = 0;
        for (size_t qi = 0; qi < curn; qi++) {
            uint64_t p = curq[qi];
            uint64_t ids[MAXR];
            for (int i = 0; i < k; i++) ids[i] = (p / radices[i]) % (uint64_t)subs[i].nsub;
            for (int d = 0; d < 4; d++) {
                uint64_t np = 0;
                for (int i = 0; i < k; i++) {
                    uint64_t nid = (uint64_t)subs[i].trans[ids[i] * 4 + d];
                    np += radices[i] * nid;
                }
                if (dense) {
                    if (seen[np >> 6] & (1ull << (np & 63))) continue;
                    seen[np >> 6] |= 1ull << (np & 63);
                } else {
                    map_maybe_grow(&seenmap);
                    int found; map_get(&seenmap, np, &found);
                    if (found) continue;
                    map_put(&seenmap, np, 0);
                }
                if (isgoal_state(np)) return depth;
                if (ntxn == nqcap) {
                    nqcap *= 2;
                    curq = realloc(curq, sizeof(uint64_t)*nqcap);
                    nxtq = realloc(nxtq, sizeof(uint64_t)*nqcap);
                }
                nxtq[ntxn++] = np;
            }
        }
        fprintf(stderr, "depth %d frontier %zu visited %zu\n", depth, ntxn, seenmap.size);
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


// two-robot shared-component BFS with 128-bit keys (component up to 128)
static int solve_tuples2_wide(int *mv, int sz, int r0, int r1, int *shelters, int nsh) {
    WMap vis; wmap_init(&vis, 1<<16);
    size_t qcap=1<<16, nqc=qcap;
    M128 *curq=malloc(sizeof(M128)*qcap), *nxtq=malloc(sizeof(M128)*qcap);
    M128 s0={0,0}; if(r0<64)s0.lo=1ull<<r0; else s0.hi=1ull<<(r0-64);
    if(r1<64)s0.lo|=1ull<<r1; else s0.hi|=1ull<<(r1-64);
    wmap_put(&vis,s0,0);
    size_t curn=1; curq[0]=s0;
    int depth=0;
    while(curn){
        depth++; size_t ntxn=0;
        for(size_t qi=0;qi<curn;qi++){
            M128 p=curq[qi];
            int a=-1,b=-1; uint64_t x=p.lo;
            while(x){int u=__builtin_ctzll(x);x&=x-1; if(a<0)a=u; else b=u;}
            x=p.hi;
            while(x){int u=__builtin_ctzll(x)+64;x&=x-1; if(a<0)a=u; else b=u;}
            for(int d=0;d<4;d++){
                int na=mv[a*4+d], nb=mv[b*4+d];
                if(na==nb) continue; // distinctness: forbid co-occupancy
                M128 np={0,0};
                {int vs2[2]={na,nb}; for(int t2=0;t2<2;t2++){int v2=vs2[t2]; if(v2<64)np.lo|=1ull<<v2; else np.hi|=1ull<<(v2-64);}}
                wmap_grow(&vis);
                int found; wmap_get(&vis,np,&found);
                if(found) continue;
                wmap_put(&vis,np,0);
                int ga=0,gb=0;
                for(int j=0;j<nsh;j++){ if(shelters[j]==na)ga=1; if(shelters[j]==nb)gb=1; }
                if(ga&&gb) return depth;
                if(ntxn==nqc){nqc*=2; curq=realloc(curq,sizeof(M128)*nqc); nxtq=realloc(nxtq,sizeof(M128)*nqc);}
                nxtq[ntxn++]=np;
            }
        }
        fprintf(stderr,"t2 depth %d frontier %zu\n", depth, ntxn);
        { M128 *t=curq; curq=nxtq; nxtq=t; curn=ntxn; }
    }
    fprintf(stderr,"unreachable\n"); exit(3);
}


// two-robot shared-component BFS, arbitrary component size, packed uint64 keys
static int solve_tuples2(int *mv, int sz, int r0, int r1, int *shelters, int nsh) {
    Map vis; map_init(&vis, 1<<16);
    size_t qcap=1<<16, nqc=qcap;
    uint64_t *curq=malloc(sizeof(uint64_t)*qcap), *nxtq=malloc(sizeof(uint64_t)*qcap);
    uint64_t s0=(uint64_t)r0*(uint64_t)sz+(uint64_t)r1;
    map_put(&vis,s0,0);
    size_t curn=1; curq[0]=s0;
    int depth=0;
    while(curn){
        depth++; size_t ntxn=0;
        for(size_t qi=0;qi<curn;qi++){
            uint64_t p=curq[qi];
            int a=(int)(p/(uint64_t)sz), b=(int)(p%(uint64_t)sz);
            for(int d=0;d<4;d++){
                int na=mv[a*4+d], nb=mv[b*4+d];
                if(na==nb) continue;
                uint64_t np=(uint64_t)na*(uint64_t)sz+(uint64_t)nb;
                map_maybe_grow(&vis);
                int found; map_get(&vis,np,&found);
                if(found) continue;
                map_put(&vis,np,0);
                int ga=0,gb=0;
                for(int j=0;j<nsh;j++){ if(shelters[j]==na)ga=1; if(shelters[j]==nb)gb=1; }
                if(ga&&gb) return depth;
                if(ntxn==nqc){nqc*=2; curq=realloc(curq,sizeof(uint64_t)*nqc); nxtq=realloc(nxtq,sizeof(uint64_t)*nqc);}
                nxtq[ntxn++]=np;
            }
        }
        fprintf(stderr,"t2 depth %d frontier %zu\n", depth, ntxn);
        { uint64_t *t=curq; curq=nxtq; nxtq=t; curn=ntxn; }
    }
    fprintf(stderr,"unreachable\n"); exit(3);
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
        int robpercomp[4096]; for (int i = 0; i < ncomp; i++) robpercomp[i] = 0;
        for (int i = 0; i < nrob; i++) robpercomp[comp[robots[i]]]++;
        fprintf(stderr,"REGION %d ncells=%d nrob=%d ncomp=%d sizes:", ri, ncells, nrob, ncomp);
        for(int i=0;i<ncomp && i<6;i++) fprintf(stderr," %d", compsize[i]);
        fprintf(stderr,"\n");
        for(int i=0;i<nrob;i++) fprintf(stderr,"  rob%d comp%d\n", i, comp[robots[i]]);
        int alone = 1;
        for (int i = 0; i < ncomp; i++) if (robpercomp[i] > 1) alone = 0;
        int ans;
        if (alone) {
            // subset mode needs component size <= 64 (uint64 masks)
            int small = 1;
            for (int i = 0; i < ncomp; i++) if (compsize[i] > 128) small = 0;
            if (nrob == 2 && (compsize[0] > 128 || compsize[ncomp-1] > 128)) {
                // exact joint position-pair BFS (independent robots, big components)
                int sh0=-1, sh1=-1;
                for (int j = 0; j < nsh; j++) {
                    if (comp[shelters[j]] == comp[robots[0]]) sh0 = shelters[j];
                    if (comp[shelters[j]] == comp[robots[1]]) sh1 = shelters[j];
                }
                ans = solve_tuples2(mv, ncells, robots[0], robots[1], (int[]){sh0, sh1}, 2);
            } else if (small) {
                WSub subs[MAXR]; int starts[MAXR];
                // renumber cells component-locally so masks fit in uint64
                for (int i = 0; i < nrob; i++) {
                    int cid = comp[robots[i]];
                    int sh = -1;
                    for (int j = 0; j < nsh; j++) if (comp[shelters[j]] == cid) sh = shelters[j];
                    int localid[4096]; for (int j = 0; j < ncells; j++) localid[j] = -1;
                    int nn = 0;
                    for (int j = 0; j < ncells; j++) if (comp[j] == cid) localid[j] = nn++;
                    int *lmv = malloc(sizeof(int) * nn * 4);
                    for (int j = 0; j < ncells; j++) if (comp[j] == cid)
                        for (int d = 0; d < 4; d++)
                            lmv[localid[j] * 4 + d] = localid[mv[j * 4 + d]];
                    subs[i] = build_wsub(lmv, localid[robots[i]], localid[sh], nn);
                    starts[i] = 0;
                    free(lmv);
                }
                ans = solve_subsets(nrob, subs, starts);
            } else {
                fprintf(stderr, "mixed big components unsupported\n"); return 2;
            }
        } else {
            // find the shared component; only fully-supported case handled
            int shared=-1, cnt=0;
            for (int i = 0; i < ncomp; i++) if (robpercomp[i] > 1) { shared = i; cnt = robpercomp[i]; }
            if (cnt == 2 && nrob == 2) {
                int cid = shared;
                int localid[4096]; for (int j = 0; j < ncells; j++) localid[j] = -1;
                int nn = 0;
                for (int j = 0; j < ncells; j++) if (comp[j] == cid) localid[j] = nn++;
                int *lmv = malloc(sizeof(int) * nn * 4);
                for (int j = 0; j < ncells; j++) if (comp[j] == cid)
                    for (int d = 0; d < 4; d++)
                        lmv[localid[j] * 4 + d] = localid[mv[j * 4 + d]];
                int sh_local[8], nshl = 0;
                for (int j = 0; j < nsh; j++) if (comp[shelters[j]] == cid) sh_local[nshl++] = localid[shelters[j]];
                if (nn <= 128) ans = solve_tuples2_wide(lmv, nn, localid[robots[0]], localid[robots[1]], sh_local, nshl);
                else {
                    // packed BFS on the component directly
                    int comp_cells[4096]; for (int j = 0; j < ncells; j++) if (comp[j]==cid) comp_cells[j]=0;
                    (void)comp_cells;
                    ans = solve_tuples2(lmv, nn, localid[robots[0]], localid[robots[1]], sh_local, nshl);
                }
                free(lmv);
            } else {
                ans = solve_tuples(ncells, mv, nrob, robots, shelters, nsh);
            }
        }
        printf("%d\n", ans);
        free(mv);
    }
    return 0;
}
