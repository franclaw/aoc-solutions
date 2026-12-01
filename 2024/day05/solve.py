import sys, functools

rules=[]; updates=[]
sec=0
for line in open(sys.argv[1]):
    line=line.strip()
    if not line: continue
    if '|' in line: rules.append(tuple(map(int,line.split('|'))))
    else: updates.append(list(map(int,line.split(','))))

def ok(u):
    pos={p:i for i,p in enumerate(u)}
    return all(pos[a]<pos[b] for a,b in rules if a in pos and b in pos)

def fix(u):
    # topological order restricted to this update (guaranteed unique by puzzle)
    return sorted(u, key=functools.cmp_to_key(
        lambda a,b: -1 if (a,b) in ruleset else (1 if (b,a) in ruleset else 0)))

ruleset=set(rules)
p1=sum(u[len(u)//2] for u in updates if ok(u))
p2=sum(fix(u)[len(u)//2] for u in updates if not ok(u))
print('p1', p1)
print('p2', p2)
