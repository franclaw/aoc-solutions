import sys
from collections import deque

def parse(text):
    return [(int(a),int(b)) for a,b in re.findall(r'(\d+),(\d+)',text)] if False else [tuple(map(int,l.split(','))) for l in text.strip().split('\n')]

def bfs(corrupt, N):
    start=(0,0); goal=(N-1,N-1)
    if start in corrupt or goal in corrupt: return None
    q=deque([(0,0,0)]); seen={(0,0)}
    while q:
        x,y,d=q.popleft()
        if (x,y)==goal: return d
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            nx,ny=x+dx,y+dy
            if 0<=nx<N and 0<=ny<N and (nx,ny) not in corrupt and (nx,ny) not in seen:
                seen.add((nx,ny)); q.append((nx,ny,d+1))
    return None

def p1(bytes_, N, k):
    return bfs(set(bytes_[:k]), N)

def p2_search(bytes_, N):
    lo,hi=0,len(bytes_)-1
    # find first index i s.t. bytes[:i+1] blocks the path
    if bfs(set(bytes_), N) is not None: return None
    while lo<hi:
        mid=(lo+hi)//2
        if bfs(set(bytes_[:mid+1]), N) is None: hi=mid
        else: lo=mid+1
    return bytes_[lo]

if __name__=='__main__':
    import re
    data=open(sys.argv[1]).read()
    if sys.argv[1].endswith('puzzle.md'):
        bytes_=[tuple(map(int,m.split(','))) for m in re.findall(r'^\d+,\d+$', data, re.M)]
        N,k=7,12
    else:
        bytes_=[tuple(map(int,l.split(','))) for l in data.strip().split('\n')]
        N=int(sys.argv[2]) if len(sys.argv)>2 else 71
        k=int(sys.argv[3]) if len(sys.argv)>3 else 1024
    print('p1', p1(bytes_, N, k))
    if '--p2' in sys.argv:
        r=p2_search(bytes_, N)
        print('p2', '%d,%d'%r if r else None)
