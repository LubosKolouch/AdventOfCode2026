#!/usr/bin/env python3
import sys
from pathlib import Path


def apply_btn(val: int, btn: str) -> int:
    b = btn.strip("[]")
    if b == "oct":
        return int(oct(val)[2:])
    if b == "bksp":
        s = str(val)
        return int(s[:-1]) if len(s) > 1 else 0
    if b.startswith("*"):
        return val * int(b[1:])
    if b.startswith("/"):
        return val // int(b[1:])
    if "->" in b:
        a, c = b.split("->")
        return int(str(val).replace(a, c))
    return int(b) if val == 0 else int(str(val) + b)


def part1(btns: list[str], steps: int = 3) -> int:
    seen = {0}
    frontier = {0}
    for _ in range(steps):
        nxt = set()
        for v in frontier:
            for b in btns:
                nv = apply_btn(v, b)
                if nv not in seen:
                    seen.add(nv)
                    nxt.add(nv)
        frontier = nxt
    return sum(seen)


def part2(btns: list[str], max_val: int = 9999) -> int:
    seen = {0}
    q = [0]
    while q:
        nxt = []
        for v in q:
            for b in btns:
                nv = apply_btn(v, b)
                if nv <= max_val and nv not in seen:
                    seen.add(nv)
                    nxt.append(nv)
        q = nxt
    return sum(seen)


if __name__ == "__main__":
    btns = Path(sys.argv[1] if len(sys.argv) > 1 else "input.txt").read_text().split()
    print("Part 1:", part1(btns))
    print("Part 2:", part2(btns))
