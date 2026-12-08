#!/usr/bin/env python3
"""AoC 2026 Day 8: Word Pass."""
import re
import sys

from solve_p2 import char_at


def extend(seed: str, target_len: int) -> str:
    s = seed
    n = 1
    while len(s) < target_len:
        chunk = s[n - 1 : n - 1 + n]
        s += chunk[::-1]
        n += 1
    return s


def parse(text: str):
    seed = re.search(r"Seed: (\w+)", text).group(1)
    start = int(re.search(r"Password start: (\d+)", text).group(1))
    length = int(re.search(r"Password length: (\d+)", text).group(1))
    return seed, start, length


def password(text: str) -> str:
    seed, start, length = parse(text)
    s = extend(seed, start - 1 + length)
    return s[start - 1 : start - 1 + length]


def main() -> None:
    data = open(sys.argv[1]).read()
    p = password(data)
    print("p1", p)
    seed, start, length = parse(data)
    p2 = "".join(char_at(seed, start + 100_000_000_000_000 + i) for i in range(length))
    print("p2", p2)


if __name__ == "__main__":
    main()
