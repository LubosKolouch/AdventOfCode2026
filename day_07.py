#!/usr/bin/env python3
import re
import sys
from fractions import Fraction
from pathlib import Path


def solve(text: str, target: str) -> tuple[int, int]:
    eqs = []
    names = set()
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if m := re.match(r"^([A-Z]+) is at (-?\d+),(-?\d+)$", line):
            u, x, y = m.group(1), int(m.group(2)), int(m.group(3))
            names.add(u)
            eqs.append(({u: Fraction(1)}, Fraction(x), Fraction(y)))
        elif m := re.match(r"^([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)$", line):
            u, dx, dy, v = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
            names.update([u, v])
            eqs.append(({u: Fraction(1), v: Fraction(-1)}, Fraction(dx), Fraction(dy)))
        elif m := re.match(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$", line):
            u, a, b = m.group(1), m.group(2), m.group(3)
            names.update([u, a, b])
            d: dict[str, Fraction] = {}
            d[u] = d.get(u, Fraction(0)) + 2
            d[a] = d.get(a, Fraction(0)) - 1
            d[b] = d.get(b, Fraction(0)) - 1
            eqs.append((d, Fraction(0), Fraction(0)))

    vars_list = sorted(names)
    idx = {v: i for i, v in enumerate(vars_list)}
    n = len(vars_list)
    mat = []
    for d, rx, ry in eqs:
        row = [Fraction(0)] * (n + 2)
        for k, val in d.items():
            row[idx[k]] = val
        row[n], row[n + 1] = rx, ry
        mat.append(row)

    pivots = {}
    r = 0
    for c in range(n):
        piv = next((i for i in range(r, len(mat)) if mat[i][c] != 0), None)
        if piv is None:
            continue
        mat[r], mat[piv] = mat[piv], mat[r]
        f = mat[r][c]
        mat[r] = [x / f for x in mat[r]]
        for i in range(len(mat)):
            if i != r and mat[i][c] != 0:
                factor = mat[i][c]
                mat[i] = [mat[i][j] - factor * mat[r][j] for j in range(n + 2)]
        pivots[c] = r
        r += 1

    row = mat[pivots[idx[target]]]
    return int(row[n]), int(row[n + 1])


if __name__ == "__main__":
    text = Path(sys.argv[1] if len(sys.argv) > 1 else "input.txt").read_text()
    x1, y1 = solve(text, "SHOVEL")
    x2, y2 = solve(text, "X")
    print(f"Part 1: {x1},{y1}")
    print(f"Part 2: {x2},{y2}")
