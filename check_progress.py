#!/usr/bin/env python3
"""Per-day completion checker via GET: counts inline 'solved' markers on each day page."""
import re, sys, time, urllib.request, pathlib
C=(pathlib.Path.home()/'.config/aoc/session').read_text().strip()
UA='https://github.com/franclaw [mailto:franclaw@users.noreply.github.com]'
year=int(sys.argv[1]); days=[int(x) for x in sys.argv[2:]] if len(sys.argv)>2 else range(1,26)
tot=None
for d in days:
    req=urllib.request.Request(f'https://adventofcode.com/{year}/day/{d}', headers={'Cookie':'session='+C,'User-Agent':UA})
    t=urllib.request.urlopen(req, timeout=30).read().decode()
    st=re.search(r'star-count">(\d+)', t)
    tot=st.group(1) if st else tot
    # solved markers (real + simulated variants)
    p1 = ('That is not your correct answer' in t) or re.search(r"Your puzzle answer was", t) or ('first half of this puzzle is complete' in t)
    p1s = bool(re.search(r'puzzle answer was', t))  # count below
    n_answers=len(re.findall(r'puzzle answer was', t))
    half1='first half of this puzzle is complete' in t
    half2='second half' in t and 'complete' in t
    parts=('P1' if (n_answers>=1 or half1) else '--')+(' P2' if (n_answers>=2 or half2) else ' --')
    print(f'{year}/{d:02d}: {parts}  (answer-markers={n_answers} h1={int(half1)} h2={int(half2)})')
    time.sleep(2)
print('YEAR-TOTAL:', tot)
