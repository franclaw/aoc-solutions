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

def make_vecs(n,seed=42):
    rnd=random.Random(seed)
    vecs=[]
    for i in range(n):
        x=rnd.getrandbits(n) if i>2 else [0,(1<<n)-1,rnd.getrandbits(n)//2][i]
        y=rnd.getrandbits(n) if i>2 else (0 if i==0 else (1<<n)-1 if i==1 else rnd.getrandbits(n))
        vecs.append((x,y))
    return vecs

def wrong_bits(order, gates, xbits, ybits, znames, vecs, expected_fn):
    bad=set()
    prod={g[0] for g in gates}
    for x,y in vecs:
        init=dict(zip(xbits,[(x>>i)&1 for i in range(len(xbits))]))
        init.update(zip(ybits,[(y>>i)&1 for i in range(len(ybits))]))
        vals2=dict(init)
        for out,op,a,b in order:
            va=vals2[a]; vb=vals2[b]
            vals2[out]= {'AND':va&vb,'OR':va|vb,'XOR':va^vb}[op]
        got=0; exp=expected_fn(x,y)&((1<<len(znames))-1)
        for i,w in enumerate(znames):
            got |= vals2.get(w,0)<<i
        d=got^exp
        i=0
        while d and i<len(znames):
            if d&1: bad.add(i)
            d>>=1; i+=1
    return bad

def cone_for(gates, zi):
    prod={g[0]: g for g in gates}
    seen=set(); stack=[zi]
    while stack:
        w=stack.pop()
        g=prod.get(w)
        if g is None or g[0] in seen: continue
        seen.add(g[0])
        stack.extend([g[2],g[3]])
    return seen

def solve_swaps(vals, gates, nbits, required=4, expected_fn=lambda x,y:x+y, znames=None):
    xbits=[f'x{i:02d}' for i in range(nbits)]
    ybits=[f'y{i:02d}' for i in range(nbits)]
    if znames is None: znames=[f'z{i:02d}' for i in range(nbits+1)]
    vecs_big=make_vecs(24,nbits)
    vecs_small=vecs_big[:6]
    outs=[g[0] for g in gates]
    found=[]
    def dfs(cur_gates, used):
        order=topo(cur_gates)
        bad=wrong_bits(order, cur_gates, xbits, ybits, znames, vecs_big, expected_fn)
        if not bad:
            if len(used)//2==required:
                found.append(sorted(used)); return True
            return False
        i=min(bad)
        cone=cone_for(cur_gates, znames[i])
        for a in outs:
            if a not in cone: continue
            for b in outs:
                if a==b or a in used or b in used: continue
                ng=[list(g) for g in cur_gates]
                ia=next(k for k,g2 in enumerate(ng) if g2[0]==a)
                ib=next(k for k,g2 in enumerate(ng) if g2[0]==b)
                ng[ia][0], ng[ib][0] = b, a
                o2=topo(ng)
                if len(o2)!=len(ng): continue
                b1=wrong_bits(o2, ng, xbits, ybits, znames, vecs_small, expected_fn)
                if i in b1: continue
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
