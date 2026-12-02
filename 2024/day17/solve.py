import re, sys

def run(prog,A,B=0,C=0,cap=None):
    ip=0; out=[]; steps=0
    def combo(o):
        if o<=3: return o
        return [A,B,C][o-4]
    while 0<=ip<len(prog)-1:
        steps+=1
        if steps>10_000_000: raise RuntimeError('loop guard: program did not halt')
        op=prog[ip]; o=prog[ip+1]
        if op==0: A >>= combo(o); ip+=2
        elif op==1: B^=o; ip+=2
        elif op==2: B=combo(o)&7; ip+=2
        elif op==3: ip=o if A else ip+2
        elif op==4: B^=C; ip+=2
        elif op==5:
            out.append(combo(o)&7)
            if cap and len(out)>=cap: return (A,B,C,out)
            ip+=2
        elif op==6: B=A>>combo(o); ip+=2
        elif op==7: C=A>>combo(o); ip+=2
    return A,B,C,out

def p2_search(prog):
    # Backward construction: maintain all v such that run(v) outputs exactly the
    # remaining suffix prog[k:]. Start from the post-loop state {0}: the loop
    # continues iff A>>3 != 0 after adv. Each preimage of u>>3==v is u=8v+r,
    # r in 0..7. Forward low-bit-first would be wrong: here an output can read
    # bits ABOVE the group being fixed (cdv shift up to 7), so it prunes truth.
    cands=[0]
    for k in range(len(prog)-1,-1,-1):
        nxt=[]
        for v in cands:
            for r in range(8):
                u=v*8+r
                if run(prog,u)[3]==prog[k:]:
                    nxt.append(u)
        cands=nxt
        if not cands: return None
    return min(cands)

def parse(text):
    A,B,C=map(int,re.findall(r'Register [ABC]: (\d+)',text))
    prog=[int(x) for x in re.search(r'Program: ([\d,]+)',text).group(1).split(',')]
    return A,B,C,prog

if __name__=='__main__':
    A,B,C,prog=parse(open(sys.argv[1]).read())
    print('p1', ','.join(map(str, run(prog,A,B,C)[3])))
    a=p2_search(prog)
    print('p2', a if a is not None else 'NOT FOUND')
