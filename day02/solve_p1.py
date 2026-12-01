#!/usr/bin/env python3
import sys

EXAMPLE_RANGES = ("11-22,95-115,998-1012,1188511880-1188511890,222220-222224,"
                  "1698522-1698528,446443-446449,38593856-38593862,565653-565659,"
                  "824824821-824824827,2121212118-2121212124")
EXAMPLE_EXPECTED = 1227775554

def invalid(n: int) -> bool:
    s = str(n)
    L = len(s)
    return L % 2 == 0 and s[:L//2] == s[L//2:]

def total(ranges_csv: str) -> int:
    t = 0
    for rng in ranges_csv.replace("\n", "").replace(" ", "").split(","):
        if not rng:
            continue
        a, b = rng.split("-")
        for n in range(int(a), int(b) + 1):
            if invalid(n):
                t += n
    return t

def main():
    ex = total(EXAMPLE_RANGES)
    print(f"example={ex} expected={EXAMPLE_EXPECTED} match={ex == EXAMPLE_EXPECTED}")
    if ex != EXAMPLE_EXPECTED:
        sys.exit(1)
    data = open(sys.argv[1]).read().strip()
    ans = total(data)
    print(f"answer={ans}")

if __name__ == "__main__":
    main()
