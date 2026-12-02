import re, sys
from itertools import combinations

def parse(text):
    adj={}
    for l in text.split('\n'):
        if not re.fullmatch(r'[a-z]+-[a-z]+', l): continue
        a,b=l.split('-')
        adj.setdefault(a,set()).add(b)
        adj.setdefault(b,set()).add(a)
    return adj

def p1(adj):
    seen=set(); n=0
    for a in adj:
        for b,c in combinations(sorted(adj[a]),2):
            if c in adj[b]:
                trip=tuple(sorted((a,b,c)))
                if trip not in seen and any(x[0]=='t' for x in trip):
                    seen.add(trip)
                    n+=1
    return n

def bron_kerbosch(adj):
    best=[]
    def bk(R,P,X):
        nonlocal best
        if not P and not X:
            if len(R)>len(best): best=list(R)
            return
        # pivot
        u=max(P|X,key=lambda v:len(adj.get(v,()))) if P|X else None
        for v in list(P):
            if u is not None and v in adj.get(u,()): continue
            bk(R|{v}, P&adj.get(v,set()), X&adj.get(v,set()))
            P=P-{v}; X=X|{v}
    bk(set(), set(adj), set())
    return ','.join(sorted(best))

if __name__=='__main__':
    adj=parse(open(sys.argv[1]).read())
    if sys.argv[1]=='puzzle.md':
        # example block: lines like kh-tc
        import re
        m=re.findall(r'^[a-z]{2}-[a-z]{2}$', open(sys.argv[1]).read(), re.M)
        ex=parse('\n'.join(m))
        print('example p1', p1(ex))          # expect 7
        print('example p2', bron_kerbosch(ex))
    else:
        print('p1', p1(adj))
        print('p2', bron_kerbosch(adj))
