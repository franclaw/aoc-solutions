import sys

def parse(text):
    keys=[]
    for blk in text.strip().split('\n\n'):
        rows=blk.split('\n')
        if len(rows)<2: continue
        if rows[0]=='#####':
            # lock or key: counts are rows[1:] minus bottom all-dot row
            w=len(rows[0])
            counts=[0]*w
            for r in rows[1:-1]:
                for i,c in enumerate(r):
                    if c=='#': counts[i]+=1
            keys.append((rows[0][0],counts))  # '#'=lock(top solid) or key(bottom solid)
    return keys

def count_pairs(text):
    keys=parse(text)
    locks=[c for _,c in keys]
    # reclassify: solid top row = lock; solid bottom row = key
    locks=[]; keys2=[]
    for blk in text.strip().split('\n\n'):
        rows=blk.rstrip().split('\n')
        w=len(rows[0])
        counts=[0]*w
        for r in rows[1:-1]:
            for i,c in enumerate(r):
                if c=='#': counts[i]+=1
        (locks if rows[0]=='#'*w else keys2).append(counts)
    n=0
    for a in locks:
        for b in keys2:
            if all(x+y<=5 for x,y in zip(a,b)): n+=1
    return n, len(locks), len(keys2)

if __name__=='__main__':
    txt=open(sys.argv[1]).read()
    n,nl,nk=count_pairs(txt)
    print('p1', n, f'({nl} locks x {nk} keys)')
    print('p2 solved by completing day 25!')
