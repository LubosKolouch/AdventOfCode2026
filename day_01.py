#!/usr/bin/env python3
import sys
from collections import Counter
from pathlib import Path


def solve(text: str) -> tuple[int, int]:
    nums = [int(x) for x in text.split()]
    counts = Counter(nums)
    top3 = counts.most_common(3)
    bot3 = counts.most_common()[:-4:-1]
    p1 = top3[0][0] * top3[1][0] * top3[2][0]
    p2 = bot3[0][0] * bot3[1][0] * bot3[2][0]
    return p1, p2


if __name__ == "__main__":
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "input.txt")
    p1, p2 = solve(path.read_text())
    print("Part 1:", p1)
    print("Part 2:", p2)
