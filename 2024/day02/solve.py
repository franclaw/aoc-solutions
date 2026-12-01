import sys

def safe(levels, damp=False):
    diffs=[b-a for a,b in zip(levels,levels[1:])]
    def ok(ds):
        return all(1<=d<=3 for d in ds) or all(-3<=d<=-1 for d in ds)
    if ok(diffs): return True
    if damp:
        for i in range(len(levels)):
            sub=levels[:i]+levels[i+1:]
            sd=[b-a for a,b in zip(sub,sub[1:])]
            if ok(sd): return True
    return False

def count(path, damp):
    n=0
    for line in open(path):
        if line.strip():
            lv=[int(x) for x in line.split()]
            if safe(lv,damp): n+=1
    return n

if __name__=='__main__':
    print('p1', count(sys.argv[1], False))
    print('p2', count(sys.argv[1], True))
