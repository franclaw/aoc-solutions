#!/usr/bin/env python3
import sys

EXAMPLE = """123 328  51 64 
 45 64  387 23 
  6 98  215 314
*   +   *   +  
"""

def solve(text):
    lines = text.split("\n")
    while lines and lines[-1] == "":
        lines.pop()
    w = max((len(l) for l in lines), default=0)
    rows = [l.ljust(w) for l in lines]
    total = 0
    col = 0
    while col < w:
        # skip separator columns (all spaces)
        if all(r[col] == " " for r in rows):
            col += 1
            continue
        start = col
        while col < w and any(r[col] != " " for r in rows):
            col += 1
        # block = columns start..col-1
        op = None
        nums = []
        cur = []
        for r in rows:
            seg = r[start:col]
            if any(c in "+*" for c in seg):
                op = next(c for c in seg if c in "+*")
                continue
            if any(c.isdigit() for c in seg):
                cur.append("".join(c for c in seg if c.isdigit()))
            else:
                if cur:
                    nums.append(int("".join(cur)))
                    cur = []
        if cur:
            nums.append(int("".join(cur)))
        if op == "+":
            total += sum(nums)
        elif op == "*":
            p = 1
            for n in nums:
                p *= n
            total += p
    return total

if __name__ == "__main__":
    assert solve(EXAMPLE) == 4277556, "example check failed"
    print("example check passed: 4277556")
    path = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    with open(path) as f:
        print(solve(f.read()))
