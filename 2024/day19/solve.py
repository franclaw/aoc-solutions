import sys

def parse(text):
    towels_s, designs_s = text.strip().split('\n\n',1)
    towels=towels_s.split(', ')
    designs=designs_s.split('\n')
    return towels, designs

def count(towels, design):
    ways=[0]*(len(design)+1); ways[0]=1
    for i in range(1,len(design)+1):
        for t in towels:
            if i>=len(t) and design[i-len(t):i]==t:
                ways[i]+=ways[i-len(t)]
    return ways[-1]

def solve(text):
    towels, designs = parse(text)
    tw=set(towels)
    p1=sum(1 for d in designs if count(tw,d)>0)
    p2=sum(count(tw,d) for d in designs)
    return p1,p2

if __name__=='__main__':
    print('p1 %d\np2 %d' % solve(open(sys.argv[1]).read()))
