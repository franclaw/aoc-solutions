import re, sys

data=open(sys.argv[1]).read()

# Part 1: every well-formed mul(X,Y)
p1=sum(int(a)*int(b) for a,b in re.findall(r'mul\((\d{1,3}),(\d{1,3})\)', data))
print('p1', p1)

# Part 2: enabled-state machine over do()/don't()/mul()
enabled=True; p2=0
for m in re.finditer(r"do\(\)|don't\(\)|mul\((\d{1,3}),(\d{1,3})\)", data):
    t=m.group(0)
    if t=='do()': enabled=True
    elif t=="don't()": enabled=False
    elif enabled: p2+=int(m.group(1))*int(m.group(2))
print('p2', p2)
