#!/usr/bin/env python3
import sys

def max_two(line: str) -> int:
    best = 0
    n = len(line)
    for i in range(n):
        for j in range(i + 1, n):
            v = (ord(line[i]) - 48) * 10 + (ord(line[j]) - 48)
            if v > best:
                best = v
    return best

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    total = 0
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                total += max_two(line)
    print(total)

if __name__ == "__main__":
    main()
