#!/usr/bin/env python3
import sys
from pathlib import Path


def part1(lines: list[str]) -> int:
    h, w = len(lines), len(lines[0])
    cnt = 0
    for r in range(h):
        for c in range(w):
            if lines[r][c] != "#":
                continue
            for s in range(1, min(h - 1 - r, w - 1 - c) + 1):
                if lines[r][c + s] == "#" and lines[r + s][c] == "#" and lines[r + s][c + s] == "#":
                    cnt += 1
    return cnt


def part2(lines: list[str]) -> int:
    pts = [(r, c) for r, row in enumerate(lines) for c, ch in enumerate(row) if ch == "#"]
    pset = set(pts)
    cnt = 0
    for r1, c1 in pts:
        for r2, c2 in pts:
            dr, dc = r2 - r1, c2 - c1
            if dr > 0 and dc >= 0:
                if (r2 - dc, c2 + dr) in pset and (r1 - dc, c1 + dr) in pset:
                    cnt += 1
    return cnt


if __name__ == "__main__":
    lines = [l.strip() for l in Path(sys.argv[1] if len(sys.argv) > 1 else "input.txt").read_text().splitlines() if l.strip()]
    print("Part 1:", part1(lines))
    print("Part 2:", part2(lines))
