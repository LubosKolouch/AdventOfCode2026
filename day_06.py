#!/usr/bin/env python3
import math
import sys
from collections import defaultdict, deque
from pathlib import Path


def unfold(text: str) -> tuple[int, dict[int, tuple[int, int]]]:
    adj: dict[int, set[int]] = defaultdict(set)
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        u_s, vs_s = line.split("-")
        u = int(u_s)
        for v_s in vs_s.split(","):
            v = int(v_s)
            adj[u].add(v)
            adj[v].add(u)
    n = math.isqrt(len(adj))
    corners = [u for u, ns in adj.items() if len(ns) == 2]
    c0 = corners[0]
    n0, n1 = sorted(adj[c0])
    pos = {c0: (0, 0), n0: (0, 1), n1: (1, 0)}
    grid = {(0, 0): c0, (0, 1): n0, (1, 0): n1}

    prev, cur = c0, n0
    for c in range(2, n):
        nxt = [v for v in adj[cur] if v != prev and len(adj[v]) <= 3]
        pos[nxt[0]] = (0, c)
        grid[(0, c)] = nxt[0]
        prev, cur = cur, nxt[0]

    prev, cur = c0, n1
    for r in range(2, n):
        nxt = [v for v in adj[cur] if v != prev and len(adj[v]) <= 3]
        pos[nxt[0]] = (r, 0)
        grid[(r, 0)] = nxt[0]
        prev, cur = cur, nxt[0]

    for r in range(1, n):
        for c in range(1, n):
            up = grid[(r - 1, c)]
            left = grid[(r, c - 1)]
            cand = [v for v in adj[up] if v in adj[left] and v not in pos]
            pos[cand[0]] = (r, c)
            grid[(r, c)] = cand[0]
    return n, pos, grid


def orient(pos: dict[int, tuple[int, int]], node_id: int) -> tuple[int, int]:
    targets = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
    p1, p2, p3 = pos[1], pos[2], pos[3]
    t1, t2, t3 = targets[1], targets[2], targets[3]
    # Solve 2D affine/rigid map from 3 non-collinear points
    v1x, v1y = p2[0] - p1[0], p2[1] - p1[1]
    v2x, v2y = p3[0] - p1[0], p3[1] - p1[1]
    det = v1x * v2y - v1y * v2x
    w1x, w1y = t2[0] - t1[0], t2[1] - t1[1]
    w2x, w2y = t3[0] - t1[0], t3[1] - t1[1]
    a11 = (w1x * v2y - w2x * v1y) // det
    a12 = (-w1x * v2x + w2x * v1x) // det
    a21 = (w1y * v2y - w2y * v1y) // det
    a22 = (-w1y * v2x + w2y * v1x) // det
    dx, dy = pos[node_id][0] - p1[0], pos[node_id][1] - p1[1]
    return t1[0] + a11 * dx + a12 * dy, t1[1] + a21 * dx + a22 * dy


if __name__ == "__main__":
    text = Path(sys.argv[1] if len(sys.argv) > 1 else "input.txt").read_text()
    n, pos, grid = unfold(text)
    print("Part 1:", grid[(n // 2, n // 2)])
    x, y = orient(pos, 2026)
    print(f"Part 2: {x},{y}")
