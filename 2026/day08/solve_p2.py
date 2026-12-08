#!/usr/bin/env python3
"""AoC 2026 Day 8 Part 2: character-at-position via generation back-mapping.

Step N appends reverse(s[N-1 : N-1+N]) (0-indexed) to the string. While the
string before step N is at least 2N-1 long, the block has full length N and an
appended position pos maps back to source position 2N - o (1-indexed), where
o = pos - len_before and len_before = n0 + N(N-1)/2. That source is < 2N, so
each application shrinks pos doubly-exponentially. Rare tiny positions where
the block was truncated are resolved by direct simulation (bounded and tiny).
"""
import math
import re
import sys


def char_at(seed: str, pos: int) -> str:
    """1-indexed position in the infinitely extended string -> character."""
    n0 = len(seed)
    while pos > n0:
        need = pos - n0  # appended chars needed to cover pos
        N = math.ceil((-1 + math.sqrt(1 + 8 * need)) / 2)  # smallest N with N(N+1)/2 >= need
        while N * (N + 1) // 2 < need:
            N += 1
        while N > 1 and (N - 1) * N // 2 >= need:
            N -= 1
        len_before = n0 + (N - 1) * N // 2
        if len_before < 2 * N - 1:
            # truncated block at this step: pos is necessarily tiny; simulate.
            s = seed
            n = 1
            while len(s) < pos:
                s += s[n - 1 : n - 1 + n][::-1]
                n += 1
            return s[pos - 1]
        o = pos - len_before  # 1-indexed offset inside reversed appended block
        pos = 2 * N - o  # source position (1-indexed) before step N
    return seed[pos - 1]


def parse(text: str):
    seed = re.search(r"Seed: (\w+)", text).group(1)
    start = int(re.search(r"Password start: (\d+)", text).group(1))
    length = int(re.search(r"Password length: (\d+)", text).group(1))
    return seed, start, length


def main() -> None:
    data = open(sys.argv[1]).read()
    seed, start, length = parse(data)
    start += 100_000_000_000_000
    p2 = "".join(char_at(seed, start + i) for i in range(length))
    print("p2", p2)


if __name__ == "__main__":
    main()
