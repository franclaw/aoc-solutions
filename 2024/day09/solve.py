import sys

s=open(sys.argv[1]).read().strip()
# parse into (id, len) files and free gaps
items=[]  # list of ('f',id,len) or ('.',None,len)
fid=0
for i,ch in enumerate(s):
    n=int(ch)
    if i%2==0: items.append(['f',fid,n]); fid+=1
    else: items.append(['.',None,n])

def blocks(items):
    out=[]
    for kind,i,n in items:
        out.extend([i if kind=='f' else None]*n)
    return out

def checksum(bl):
    return sum(pos*i for pos,i in enumerate(bl) if i is not None)

def p1(items):
    bl=blocks(items)
    r=len(bl)-1
    while r>=0 and bl[r] is None: r-=1
    l=0
    while True:
        while l<=r and bl[l] is not None: l+=1
        if l>=r: break
        bl[l],bl[r]=bl[r],bl[l]
        r-=1
    return checksum(bl)

def p2(items):
    # whole-file moves: for each file from right to left, move into first gap big enough
    items=[it[:] for it in items]
    for k in range(len(items)-1,-1,-1):
        if items[k][0]!='f': continue
        _,i,n=items[k]
        for j in range(k):
            if items[j][0]=='.' and items[j][2]>=n:
                # move file into gap j
                items[k][2]=0; items[k]=['.',None,0] if False else ['f',i,0]
                rem=items[j][2]-n
                items[j]=['f',i,n]
                if rem: items.insert(j+1,['.',None,rem])
                break
    return checksum(blocks([it for it in items if it[2]>0]))

if __name__=='__main__':
    print('p1', p1(items))
    print('p2', p2(items))
