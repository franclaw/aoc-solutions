import sys, re

PAT='roygbv'
IDX={c:i for i,c in enumerate(PAT)}

def dist(program, start=0):
    p=start; total=0
    for c in program:
        d=(IDX[c]-p)%6
        total += d if d else 6
        p=IDX[c]
    return total

if __name__=='__main__':
    if sys.argv[1]=='puzzle.md':
        # examples from text
        for prog,exp in [('obbvb',16),('roygbv',11),('vbgyor',30),('vvvvvv',35)]:
            got=dist(prog)
            print(f'example {prog} = {got} (expect {exp})', 'OK' if got==exp else 'FAIL')
    else:
        prog=open(sys.argv[1]).read().strip()
        print('p1', dist(prog))
