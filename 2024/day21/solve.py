import sys
from functools import lru_cache
from collections import deque

NUM={'7':(0,0),'8':(0,1),'9':(0,2),'4':(1,0),'5':(1,1),'6':(1,2),
     '1':(2,0),'2':(2,1),'3':(2,2),'0':(3,1),'A':(3,2)}
DIR={'^':(0,1),'A':(0,2),'<':(1,0),'v':(1,1),'>':(1,2)}

def all_moves(layout, a, b):
    sx,sy=layout[a]; tx,ty=layout[b]
    valid=set(layout.values())
    q=deque([(sx,sy,'')]); best=None; res=[]
    while q:
        x,y,p=q.popleft()
        if (x,y)==(tx,ty):
            best=len(p); res.append(p); continue
        if best and len(p)>=best: continue
        for dx,dy,ch in ((1,0,'v'),(-1,0,'^'),(0,-1,'<'),(0,1,'>')):
            nx,ny=x+dx,y+dy
            if (nx,ny) in valid: q.append((nx,ny,p+ch))
    return res

@lru_cache(maxsize=None)
def movecost(k, a, b):
    """min presses I type so the robot k levels below (its arm aimed at a) presses b.
    k=0: I press the button directly."""
    if k==0: return 1
    return min(strcost(k-1, m+'A') for m in all_moves(DIR, a, b))

@lru_cache(maxsize=None)
def strcost(k, s):
    """min presses I type so the robot k levels below types string s (arm starts at 'A')."""
    if k==0: return len(s)
    tot=0; p='A'
    for c in s:
        tot+=movecost(k, p, c); p=c
    return tot

def code_len(code, robots):
    """robots = directional-keypad robots between my keypad and the code's keypad
    (p1: 2). Block strings are typed by the TOP robot's arm => strcost(robots)."""
    tot=0; p='A'
    for c in code:
        tot+=min(strcost(robots, m+'A') for m in all_moves(NUM, p, c)); p=c
    return tot

def complexity(codes, robots):
    return sum(code_len(c, robots)*int(c[:-1]) for c in codes)

if __name__=='__main__':
    if sys.argv[1]=='puzzle.md':
        for c in ['029A','980A','179A','456A','379A']:
            print(c, code_len(c,2))          # expect 68 60 68 64 64
        print('p1 example', complexity(['029A','980A','179A','456A','379A'],2))  # 126384
    else:
        codes=[l.strip() for l in open(sys.argv[1]) if l.strip()]
        print('p1', complexity(codes,2))
        print('p2', complexity(codes,25))
