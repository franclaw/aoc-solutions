import sys
from functools import lru_cache
from collections import Counter

stones=[int(x) for x in open(sys.argv[1]).read().split()]

def step(s):
    if s==0: return (1,)
    d=str(s)
    if len(d)%2==0: return (int(d[:len(d)//2]), int(d[len(d)//2:]))
    return (s*2024,)

@lru_cache(maxsize=None)
def count(s, blinks):
    if blinks==0: return 1
    return sum(count(n, blinks-1) for n in step(s))

for B in (25, 75):
    print(f'p{1 if B==25 else 2}', sum(count(s,B) for s in stones))
