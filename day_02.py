#!/usr/bin/env python3
import sys
from collections import Counter
from pathlib import Path

COLORS = "roygbv"


def part1(prog: str) -> int:
    pos = 0
    total = 0
    for c in prog.strip():
        t = COLORS.index(c)
        d = (t - pos) % 6 or 6
        total += d
        pos = t
    return total


def part2(prog: str) -> int:
    cnt = Counter(prog.strip())
    pos = 0
    total = 0
    for _ in range(sum(cnt.values())):
        best_d, best_t = -1, -1
        for c, k in cnt.items():
            if k > 0:
                t = COLORS.index(c)
                d = (t - pos) % 6 or 6
                if d > best_d:
                    best_d, best_t = d, t
        total += best_d
        cnt[COLORS[best_t]] -= 1
        pos = best_t
    return total


if __name__ == "__main__":
    text = Path(sys.argv[1] if len(sys.argv) > 1 else "input.txt").read_text()
    print("Part 1:", part1(text))
    print("Part 2:", part2(text))
