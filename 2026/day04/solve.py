import sys

def min_period(line: str) -> int:
    n = len(line)
    for p in range(1, n + 1):
        # residues[p] maps index mod p -> required color (None = unknown)
        seen = {}
        ok = True
        for i, ch in enumerate(line):
            if ch == '?':
                continue
            r = i % p
            prev = seen.get(r)
            if prev is None:
                seen[r] = ch
            elif prev != ch:
                ok = False
                break
        if ok:
            return p
    return n

def main(paths):
    total = 0
    for path in paths:
        for line in open(path):
            line = line.strip()
            if line:
                total += min_period(line)
    print(f"p1 {total}")
    joined = "".join(
        line.strip() for path in paths for line in open(path) if line.strip()
    )
    print(f"p2 {min_period(joined)}")

if __name__ == "__main__":
    main(sys.argv[1:] or ["input.txt"])
