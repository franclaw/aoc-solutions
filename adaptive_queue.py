#!/usr/bin/env python3
"""Adaptive submission: after an initial silence, submit one at a time.
On any non-CORRECT verdict (except ALREADY_SOLVED), stop immediately to
avoid extending the account penalty.
Usage: adaptive_queue.py SILENCE_S GAP_S 'YEAR DAY LEVEL' ..."""
import subprocess, sys, time, re

silence=int(sys.argv[1]); gap=int(sys.argv[2]); jobs=sys.argv[3:]
time.sleep(silence)
for j in jobs:
    y,d,lv=j.split()
    lvl='1' if lv=='p1' else '2'
    r=subprocess.run(['./aoc','try',y,d,lvl,lv], capture_output=True, text=True, timeout=300)
    out=r.stdout
    m=re.search(r'VERDICT (\w+)', out)
    v=m.group(1) if m else 'CRASH'
    print(f'{j}: {v}', flush=True)
    if v not in ('CORRECT','ALREADY_SOLVED'):
        print('ABORT — penalty active, leaving rest unsent', flush=True)
        break
    time.sleep(gap)
print('QUEUE END', flush=True)
