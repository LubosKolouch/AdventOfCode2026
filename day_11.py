#!/usr/bin/env python3
import re
import sys
from pathlib import Path

INF = 10**30


def parse(text: str):
    ops = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        m = re.match(r"^acc = (.+?)(?:\s+if\s+acc\s*([<>])\s*(-?\d+))?$", line)
        expr, cmp_op, thresh = m.group(1), m.group(2), int(m.group(3)) if m.group(3) else None
        if expr.startswith("acc + "):
            kind, val = "add", int(expr[6:])
        else:
            kind, val = "sub", int(expr.split(" - acc")[0])
        ops.append((kind, val, cmp_op, thresh))
    return ops


def part1(ops, init: int = 2026) -> int:
    acc = init
    for kind, val, cmp_op, thresh in ops:
        if cmp_op is None or (cmp_op == "<" and acc < thresh) or (cmp_op == ">" and acc > thresh):
            acc = acc + val if kind == "add" else val - acc
    return acc


def merge_intervals(ivs: list[tuple[int, int]]) -> list[tuple[int, int]]:
    ivs = [(a, b) for a, b in ivs if a <= b]
    if not ivs:
        return []
    ivs.sort()
    out = [ivs[0]]
    for a, b in ivs[1:]:
        if a <= out[-1][1] + 1:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def intersect_intervals(ivs: list[tuple[int, int]], lo: int, hi: int) -> list[tuple[int, int]]:
    res = []
    for a, b in ivs:
        na, nb = max(a, lo), min(b, hi)
        if na <= nb:
            res.append((na, nb))
    return res


def part2(ops, target: int = 2026) -> int:
    # Backward interval propagation from output == target
    ivs = [(target, target)]
    for kind, val, cmp_op, thresh in reversed(ops):
        nxt = []
        if cmp_op is None:
            for a, b in ivs:
                nxt.append((a - val, b - val) if kind == "add" else (val - b, val - a))
        else:
            t_lo, t_hi = (-INF, thresh - 1) if cmp_op == "<" else (thresh + 1, INF)
            f_lo, f_hi = (thresh, INF) if cmp_op == "<" else (-INF, thresh)
            # True branch
            pre_true = [(a - val, b - val) if kind == "add" else (val - b, val - a) for a, b in ivs]
            nxt.extend(intersect_intervals(pre_true, t_lo, t_hi))
            # False branch (no-op)
            nxt.extend(intersect_intervals(ivs, f_lo, f_hi))
        ivs = merge_intervals(nxt)
    return sum(b - a + 1 for a, b in ivs)


if __name__ == "__main__":
    ops = parse(Path(sys.argv[1] if len(sys.argv) > 1 else "input.txt").read_text())
    print("Part 1:", part1(ops))
    print("Part 2:", part2(ops))
