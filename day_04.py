#!/usr/bin/env python3
import sys
from pathlib import Path


def min_period(s: str) -> int:
    n = len(s)
    for p in range(1, n + 1):
        ok = True
        for k in range(p):
            ch = None
            for i in range(k, n, p):
                c = s[i]
                if c != "?":
                    if ch is None:
                        ch = c
                    elif ch != c:
                        ok = False
                        break
            if not ok:
                break
        if ok:
            return p
    return n


if __name__ == "__main__":
    lines = [l.strip() for l in Path(sys.argv[1] if len(sys.argv) > 1 else "input.txt").read_text().splitlines() if l.strip()]
    print("Part 1:", sum(min_period(l) for l in lines))
    print("Part 2:", min_period("".join(lines)))
