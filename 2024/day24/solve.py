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
    txt=open(sys.argv[1]).read()
    if sys.argv[1]=='puzzle.md':
        m=re.search(r'((?:[xy]\d+: \d\n)+\n(?:.+(?:OR|AND|XOR).+-> \S+\n)+)', txt)
        txt2=m.group(1)
        vals,gates=parse2(txt2)
        print('example p1', evaluate(vals,gates))   # expect 2024? read from text
    else:
        vals,gates=parse2(txt)
        print('p1', evaluate(vals,gates))
        print('p2 pending')
