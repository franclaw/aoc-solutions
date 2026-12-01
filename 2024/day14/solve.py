import re, sys

robots=[(int(a),int(b),int(c),int(d)) for a,b,c,d in re.findall(r'p=(\d+),(\d+) v=(-?\d+),(-?\d+)', open(sys.argv[1]).read())]

def safety(W,H,secs):
    q=[0,0,0,0]
    for x,y,vx,vy in robots:
        nx=(x+vx*secs)%W; ny=(y+vy*secs)%H
        wx=W//2; hy=H//2
        if nx<wx:   # left
            if ny<hy: q[0]+=1
            elif ny>hy: q[2]+=1
        elif nx>wx: # right
            if ny<hy: q[1]+=1
            elif ny>hy: q[3]+=1
    return q[0]*q[1]*q[2]*q[3]

if __name__=='__main__':
    W,H=(int(x) for x in sys.argv[2:4]) if len(sys.argv)>3 else (101,103)
    print('p1', safety(W,H,100))
    print('p2 pending')
