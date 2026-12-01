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
        elif op==6: B >>= combo(o); ip+=2
        elif op==7: C >>= combo(o); ip+=2
    return A,B,C,out

def p2_search(prog):
    n=len(prog)
    target=','.join(map(str,prog))
    cands={0}
    for depth in range(n):  # fix output digit #depth: extend candidates with 3 high bits
        nxt=set()
        for a in cands:
            for d in range(8):
                A=a|(d<<(3*depth))
                outs=run(prog,A)[3]
                if len(outs)>depth and outs[depth]==prog[depth]:
                    nxt.add(A)
        cands=nxt
        if not cands: return None
    return min(a for a in cands if run(prog,a)[3]==prog)

def parse(text):
    A,B,C=map(int,re.findall(r'Register [ABC]: (\d+)',text))
    prog=[int(x) for x in re.search(r'Program: ([\d,]+)',text).group(1).split(',')]
    return A,B,C,prog

if __name__=='__main__':
    A,B,C,prog=parse(open(sys.argv[1]).read())
    print('p1', ','.join(map(str, run(prog,A,B,C)[3])))
    print('p2 pending')
