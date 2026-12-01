import re, sys

def parse(text):
    games=[]
    for m in re.finditer(r'Button A: X\+(\d+), Y\+(\d+)\s*Button B: X\+(\d+), Y\+(\d+)\s*Prize: X=(\d+), Y=(\d+)', text):
        ax,ay,bx,by,px,py=map(int,m.groups())
        games.append((ax,ay,bx,by,px,py))
    return games

def solve_game(ax,ay,bx,by,px,py):
    # solve ax*a+bx*b=px, ay*a+by*b=py exactly
    det = ax*by - ay*bx
    if det == 0: return None
    na = px*by - py*bx
    nb = ax*py - ay*px
    if na % det or nb % det: return None
    a,b = na//det, nb//det
    if a < 0 or b < 0: return None
    return 3*a + b

def p1(games):
    return sum(c for c in (solve_game(*g) for g in games) if c)

def p2(games):
    return sum(c for c in (solve_game(ax,ay,bx,by,px+10000000000000,py+10000000000000) for ax,ay,bx,by,px,py in games) if c)

if __name__=='__main__':
    games=parse(open(sys.argv[1]).read())
    print('p1', p1(games))
    print('p2', p2(games))
