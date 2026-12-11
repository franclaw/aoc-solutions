import re
import sys

LINE = re.compile(
    r"^acc = (acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$"
)


def run(path, acc=2026):
    with open(path) as f:
        for raw in f:
            line = raw.strip()
            if not line:
                continue
            m = LINE.match(line)
            if not m:
                raise ValueError(f"unparsed line: {line!r}")
            add, a, b, op, thr = m.groups()
            if op:
                thr = int(thr)
                if (op == "<" and not acc < thr) or (op == ">" and not acc > thr):
                    continue
            if a is not None:
                acc += int(a)
            else:
                acc = int(b) - acc
    return acc


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    p1 = run(path)
    print(f"p1 {p1}")
    try:
        p2 = run(path, 0)  # placeholder until Part Two text is known
    except Exception:
        p2 = None


if __name__ == "__main__":
    main()
