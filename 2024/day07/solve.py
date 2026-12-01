import sys

def lines(path):
    out=[]
    for l in open(path):
        if not l.strip(): continue
        t,rest=l.split(':')
        out.append((int(t),[int(x) for x in rest.split()]))
    return out

def possible(target,nums,concat):
    # left-to-right evaluation; prune with target bound
    states={nums[0]}
    for n in nums[1:]:
        nxt=set()
        for s in states:
            cand=[s+n, s*n]
            if concat: cand.append(int(str(s)+str(n)))
            for v in cand:
                if v<=target: nxt.add(v)
        states=nxt
        if not states: return False
    return target in states

def total(eq,concat):
    return sum(t for t,nums in eq if possible(t,nums,concat))

if __name__=='__main__':
    eq=lines(sys.argv[1])
    print('p1', total(eq,False))
    print('p2', total(eq,True))
