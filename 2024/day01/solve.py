import sys
from collections import Counter

def load(p):
    L=[];R=[]
    for line in open(p):
        if line.strip():
            a,b=line.split()
            L.append(int(a)); R.append(int(b))
    return L,R

def p1(L,R):
    a=sorted(L); b=sorted(R)
    return sum(abs(x-y) for x,y in zip(a,b))

def p2(L,R):
    c=Counter(R)
    return sum(x*c[x] for x in L)

if __name__=='__main__':
    L,R=load(sys.argv[1])
    print('p1', p1(L,R))
    print('p2', p2(L,R))
