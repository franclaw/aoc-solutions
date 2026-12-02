import sys

def evolve(secret, n):
    prices=[]
    s=secret
    for _ in range(n):
        s^=(s*64)&0xFFFFFFFF; s&=0xFFFFFF
        s^=s//32; s&=0xFFFFFF
        s^=(s*2048)&0xFFFFFFFF; s&=0xFFFFFF
        prices.append(s%10)
    return s, prices

def p1(secrets):
    t=0
    for s in secrets:
        e,_=evolve(s,2000); t+=e
    return t

def p2(secrets, seq_len=4):
    scores={}  # seq -> per-secret best
    for s in secrets:
        _,ev=evolve(s,2000)
        pr=[s%10]+ev  # text: first price has no change; 2000 changes total
        best={}
        seen=set()
        for i in range(seq_len, len(pr)):
            seq=tuple(pr[j]-pr[j-1] for j in range(i-seq_len+1, i+1))
            if seq in seen: continue
            seen.add(seq)
            best[seq]=pr[i]
        for seq,v in best.items():
            scores[seq]=scores.get(seq,0)+v
    return max(scores.values())

if __name__=='__main__':
    secrets=[int(l) for l in open(sys.argv[1]).read().split()]
    print('p1', p1(secrets))
    print('p2', p2(secrets))
