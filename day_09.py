#!/usr/bin/env python3
import sys
from collections import deque
from pathlib import Path

SHAPE_CHARS = "|-F7LJ"
SHAPE_DIRS = [3, 12, 6, 10, 5, 9]
COSTS = [2, 3, 5, 7, 11, 13]
DIR_BIT = [1, 2, 4, 8]
OPP_DIR = [1, 0, 3, 2]
DR = [-1, 1, 0, 0]
DC = [0, 0, 1, -1]
HAS_DIR_MASK = [0, 0, 0, 0]
NO_DIR_MASK = [0, 0, 0, 0]
for s_idx, dmask in enumerate(SHAPE_DIRS):
    for d in range(4):
        if dmask & DIR_BIT[d]:
            HAS_DIR_MASK[d] |= 1 << s_idx
        else:
            NO_DIR_MASK[d] |= 1 << s_idx


def solve(text: str) -> tuple[int, int]:
    grid = [l.strip() for l in text.splitlines() if l.strip()]
    h, w = len(grid), len(grid[0])
    n = h * w
    is_wall = [False] * n
    cands = [0] * n
    total_cells = 0
    for r in range(h):
        for c in range(w):
            idx = r * w + c
            ch = grid[r][c]
            if ch == "#":
                is_wall[idx] = True
            else:
                total_cells += 1
                cands[idx] = 63 if ch == "." else (1 << SHAPE_CHARS.index(ch))

    nbrs = [[-1, -1, -1, -1] for _ in range(n)]
    for r in range(h):
        for c in range(w):
            idx = r * w + c
            if is_wall[idx]:
                continue
            for d in range(4):
                nr, nc = r + DR[d], c + DC[d]
                if 0 <= nr < h and 0 <= nc < w and not is_wall[nr * w + nc]:
                    nbrs[idx][d] = nr * w + nc

    def propagate(state: list[int], initial_q=None, check_subtours: bool = True) -> list[int] | None:
        state = state[:]
        if initial_q is None:
            q = deque(i for i in range(n) if not is_wall[i])
            in_q = [not is_wall[i] for i in range(n)]
        else:
            q = deque(initial_q)
            in_q = [False] * n
            for u in q:
                in_q[u] = True

        def push(u: int) -> None:
            if not in_q[u]:
                in_q[u] = True
                q.append(u)

        while q:
            u = q.popleft()
            in_q[u] = False
            m = state[u]
            if m == 0:
                return None
            for d in range(4):
                v = nbrs[u][d]
                if v == -1:
                    nm = m & NO_DIR_MASK[d]
                    if nm != m:
                        if nm == 0:
                            return None
                        m = state[u] = nm
                        push(u)
                else:
                    opp = OPP_DIR[d]
                    if (m & HAS_DIR_MASK[d]) == m:
                        nv = state[v] & HAS_DIR_MASK[opp]
                        if nv != state[v]:
                            if nv == 0:
                                return None
                            state[v] = nv
                            push(v)
                    elif (m & NO_DIR_MASK[d]) == m:
                        nv = state[v] & NO_DIR_MASK[opp]
                        if nv != state[v]:
                            if nv == 0:
                                return None
                            state[v] = nv
                            push(v)

            if check_subtours and not q:
                visited = [False] * n
                for i in range(n):
                    m = state[i]
                    if not is_wall[i] and (m & (m - 1)) == 0 and not visited[i]:
                        comp = []
                        endpoints = []
                        stack = [i]
                        visited[i] = True
                        while stack:
                            cur = stack.pop()
                            comp.append(cur)
                            s_idx = state[cur].bit_length() - 1
                            dmask = SHAPE_DIRS[s_idx]
                            for d in range(4):
                                if dmask & DIR_BIT[d]:
                                    nb = nbrs[cur][d]
                                    nb_m = state[nb]
                                    if (nb_m & (nb_m - 1)) == 0:
                                        if not visited[nb]:
                                            visited[nb] = True
                                            stack.append(nb)
                                    else:
                                        endpoints.append((cur, nb))
                        if not endpoints and len(comp) < total_cells:
                            return None
                        if len(endpoints) == 2:
                            (u1, v1), (u2, v2) = endpoints
                            if v1 == v2 and len(comp) + 1 < total_cells:
                                d1 = next(d for d in range(4) if nbrs[v1][d] == u1 and (SHAPE_DIRS[state[u1].bit_length() - 1] & DIR_BIT[OPP_DIR[d]]))
                                d2 = next(d for d in range(4) if nbrs[v1][d] == u2 and (SHAPE_DIRS[state[u2].bit_length() - 1] & DIR_BIT[OPP_DIR[d]]))
                                bad_s = SHAPE_DIRS.index(DIR_BIT[d1] | DIR_BIT[d2])
                                if state[v1] & (1 << bad_s):
                                    state[v1] &= ~(1 << bad_s)
                                    if state[v1] == 0:
                                        return None
                                    push(v1)
        return state

    s1 = propagate(cands, check_subtours=False)
    p1 = 0
    for r in range(h):
        for c in range(w):
            idx = r * w + c
            if not is_wall[idx] and s1[idx].bit_count() == 1:
                p1 += COSTS[s1[idx].bit_length() - 1] * (1 + r + 1000 * c)

    s0 = propagate(cands, check_subtours=True)

    def search(st: list[int]) -> list[int] | None:
        best, best_cnt = -1, 10
        for i in range(n):
            if not is_wall[i]:
                cnt = st[i].bit_count()
                if 1 < cnt < best_cnt:
                    best_cnt, best = cnt, i
                    if cnt == 2:
                        break
        if best == -1:
            return st
        m = st[best]
        for s_idx in range(6):
            if m & (1 << s_idx):
                nxt = st[:]
                nxt[best] = 1 << s_idx
                p = propagate(nxt, [best], check_subtours=True)
                if p is not None:
                    res = search(p)
                    if res is not None:
                        return res
        return None

    sol = search(s0)
    p2 = sum(
        COSTS[sol[r * w + c].bit_length() - 1] * (1 + r + 1000 * c)
        for r in range(h)
        for c in range(w)
        if not is_wall[r * w + c]
    )
    return p1, p2


if __name__ == "__main__":
    text = Path(sys.argv[1] if len(sys.argv) > 1 else "input.txt").read_text()
    p1, p2 = solve(text)
    print("Part 1:", p1)
    print("Part 2:", p2)
