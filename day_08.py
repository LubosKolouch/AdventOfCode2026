#!/usr/bin/env python3
import math
import re
import sys
from pathlib import Path


def char_at(seed: str, idx: int) -> str:
    n0 = len(seed)
    while idx >= n0:
        d = idx - n0
        n = (1 + math.isqrt(1 + 8 * d)) // 2
        while n * (n - 1) // 2 > d:
            n -= 1
        while n * (n + 1) // 2 <= d:
            n += 1
        off = d - n * (n - 1) // 2
        idx = (2 * n - 2) - off
    return seed[idx]


def solve(seed: str, start: int, length: int) -> str:
    return "".join(char_at(seed, start - 1 + i) for i in range(length))


if __name__ == "__main__":
    text = Path(sys.argv[1] if len(sys.argv) > 1 else "input.txt").read_text()
    seed = re.search(r"Seed:\s*(\S+)", text).group(1)
    start = int(re.search(r"Password start:\s*(\d+)", text).group(1))
    length = int(re.search(r"Password length:\s*(\d+)", text).group(1))
    print("Part 1:", solve(seed, start, length))
    print("Part 2:", solve(seed, start + 100_000_000_000_000, length))
