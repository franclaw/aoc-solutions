import sys, re

def parse(text):
    init_s, gates_s = text.split('\n\n')
    vals={l[:2]: int(l[-1]) for l in init_s.strip().split('\n')}
    gates=[]
    for l in gates_s.strip().split('\n'):
        parts=l.split()
        if len(parts)==3: gates.append((parts[0],'AND',parts[1],parts[2]))
        elif len(parts)==2: gates.append((parts[0],'OR',parts[1],parts[0])) if False else gates.append((parts[0],None,parts[1],parts[0]))
        else: gates.append((parts[0],parts[1],parts[2],parts[3]))
    # normalize: (out, op, in1, in2) or (in, 'OR'? ) -> fix OR lines: "p OR q -> z" has 5 tokens? Actually "x AND y -> z" =5 tokens; "x11 OR k21 -> z29" =5? tokens: x11 OR k21 -> z29 =5. "x11 k21 -> k37"? OR lines in AoC: "x11 OR k21 -> z29". All 5.
    return vals, gates

def parse2(text):
    init_s, gates_s = text.split('\n\n')
    vals={l.split(':')[0].strip(): int(l[-1]) for l in init_s.strip().split('\n')}
    gates=[]
    for l in gates_s.strip().split('\n'):
        lhs, out = l.split(' -> ')
        toks=lhs.split()
        if len(toks)==3:
            a,op,b=toks
        else:  # "p q -> r": implicit? shouldn't happen
            raise ValueError(l)
        gates.append((out, op, a, b))
    return vals, gates

def evaluate(vals, gates):
    vals=dict(vals)
    # topo evaluate with fixpoint
    for _ in range(len(gates)+5):
        for out,op,a,b in gates:
            if a in vals and b in vals:
                vals[out]= (vals[a]&vals[b]) if op=='AND' else (vals[a]|vals[b]) if op=='OR' else (vals[a]^vals[b])
    num=0; bits=sorted((int(w[1:]),w) for w in vals if w[0]=='z')
    for _,w in bits: num |= vals[w]<<int(w[1:])
    return num

if __name__=='__main__':
    pass  # real dispatch at end of file

# ---------- Part Two ----------
import random

def topo(gates):
    prod={g[0]: g for g in gates}
    indeg={g[0]: sum(1 for w in (g[2],g[3]) if w in prod) for g in gates}
    order=[]; stack=[g for g in gates if indeg[g[0]]==0]
    consumers={}
    for g in gates:
        for w in (g[2],g[3]):
            if w in prod: consumers.setdefault(w,[]).append(g)
    while stack:
        g=stack.pop(); order.append(g)
        for c in consumers.get(g[0],[]):
            indeg[c[0]]-=1
            if indeg[c[0]]==0: stack.append(c)
    return order

def sim_val(order, wire_map, init):
    vals=dict(init)
    for out,op,a,b in order:
        va=vals.get(wire_map.get(a,a)); vb=vals.get(wire_map.get(b,b))
        if va is None or vb is None: raise KeyError
        vals[out]= {'AND':va&vb,'OR':va|vb,'XOR':va^vb}[op]
    return vals

def solve_swaps(vals, gates, nbits, required=4, expected_fn=lambda x,y:x+y, znames=None):
    NV=48
    if znames is None: znames=[f'z{i:02d}' for i in range(nbits+1)]
    import random
    rnd=random.Random(42)
    vecs=[]
    for i in range(NV):
        if i==0: x,y=0,0
        elif i==1: x=y=(1<<nbits)-1
        else: x,y=rnd.getrandbits(nbits),rnd.getrandbits(nbits)
        vecs.append((x,y))
    # packed vectors: bit i = value under vec i
    Xb=0; Yb=0
    for i,(x,y) in enumerate(vecs):
        Xb |= (x&1)<<i
        Yb |= (y&1)<<i
    def pack_bit(bit, which):
        p=0
        for i,v in enumerate(vecs): p |= ((v[which]>>bit)&1)<<i
        return p
    XB=[pack_bit(b,0) for b in range(nbits)]
    YB=[pack_bit(b,1) for b in range(nbits)]
    def exp_bit(bit, carry):
        p=0
        for i,(x,y) in enumerate(vecs):
            s=((x>>bit)&1)+((y>>bit)&1)+(carry>>i)&1 if False else (((x>>bit)&1)+((y>>bit)&1)+((carry>>i)&1))
            p |= (((x>>bit)&1)^((y>>bit)&1)^((carry>>i)&1))<<i
        return p
    def sim_bits(cur):
        vals2={}
        vals2.update({f'x{i:02d}':XB[i] for i in range(nbits)})
        vals2.update({f'y{i:02d}':YB[i] for i in range(nbits)})
        for out,op,a,b in cur:
            va=vals2[a]; vb=vals2[b]
            vals2[out]= {'AND':va&vb,'OR':va|vb,'XOR':va^vb}[op]
        return vals2
    def expected_bits():
        exp={}
        for bit,w in enumerate(znames):
            p=0
            for i,(x,y) in enumerate(vecs): p |= ((expected_fn(x,y)>>bit)&1)<<i
            exp[w]=p
        return exp
    EXP=expected_bits()
    outs=[g[0] for g in gates]
    def bad_bits(vals2):
        return [i for i,w in enumerate(znames) if vals2.get(w,0)!=EXP[w]]
    def cone_for(cur, zi):
        prod={g[0]: g for g in cur}
        seen=set(); stack=[zi]
        while stack:
            w=stack.pop()
            g=prod.get(w)
            if g is None or g[0] in seen: continue
            seen.add(g[0])
            stack.extend([g[2],g[3]])
        return seen
    found=[]
    def dfs(cur, used):
        order=topo(cur)
        v=sim_bits(order)
        bad=bad_bits(v)
        if not bad:
            if len(used)//2==required:
                found.append(sorted(used)); return True
            return False
        i=bad[0]
        cone=cone_for(order, znames[i])
        ia_map={g[0]:k for k,g in enumerate(cur)}
        for a in outs:
            if a not in cone or a in used: continue
            for b in outs:
                if a==b or b in used: continue
                ng=[list(g) for g in cur]
                ng[ia_map[a]][0], ng[ia_map[b]][0] = b, a
                o2=topo(ng)
                if len(o2)!=len(ng): continue
                v2=sim_bits(o2)
                if i in bad_bits(v2): continue
                if dfs(ng, used|{a,b}): return True
        return False
    ok=dfs([list(g) for g in gates], frozenset())
    return found[0] if ok else None

if __name__=='__main__' and True:
    txt=open(sys.argv[1]).read()
    if sys.argv[1]=='puzzle.md':
        m=re.search(r'((?:[xy]\d+: \d\n)+\n(?:.+(?:OR|AND|XOR).+-> \S+\n)+)', txt)
        vals,gates=parse2(m.group(1))
        print('example p1', evaluate(vals,gates))
        sec=txt.split('Part Two')[1]
        m2=re.search(r'((?:[xy]\d\d: [01]\n)+\n(?:x\d\d AND y\d\d -> z\d\d\n?)+)', sec)
        _,gt2=parse2(m2.group(1))
        res=solve_swaps(None, gt2, 6, required=2, expected_fn=lambda x,y:x&y, znames=[f'z{i:02d}' for i in range(6)])
        print('example p2', ','.join(res) if res else 'NOT FOUND')
    else:
        vals,gates=parse2(txt)
        print('p1', evaluate(vals,gates))
        nbits=len({w[1:] for w in vals if w[0]=='x'})
        res=solve_swaps(None, gates, nbits, required=4)
        print('p2', ','.join(res) if res else 'NOT FOUND')
