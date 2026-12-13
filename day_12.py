#!/usr/bin/env python3
"""Solve Advent of Code 2026 Day 12 with a four-door hierarchical graph."""
import argparse
import heapq
import re
from pathlib import Path

INF = 10**30
# North, east, south, west
SIDES = range(4)
PORT_SIDE = {0: 0, 1: 1, 2: 2, 3: 3}


def parse_rooms(path: Path):
    text = path.read_text().strip()
    matches = list(re.finditer(r'^Room "(.)":\s*$', text, re.M))
    rooms = {}
    for i, match in enumerate(matches):
        section = text[match.end():matches[i + 1].start() if i + 1 < len(matches) else len(text)]
        lines = [line.strip() for line in section.splitlines()]
        rows = [line for line in lines if line]
        if not rows:
            raise ValueError(f"Missing maps for room {match.group(1)}")
        n = len(rows[0])
        recursive = rows[:n]
        mundane = rows[n:n * 2]
        if len(recursive) != n or len(mundane) != n:
            raise ValueError(f"Room {match.group(1)} does not have two {n}x{n} maps")
        if any(len(row) != n for row in recursive + mundane):
            raise ValueError(f"Room {match.group(1)} has a non-square map")
        rooms[match.group(1)] = (recursive, mundane)
    if not rooms:
        raise ValueError("No room definitions found")
    for name, (recursive, _) in rooms.items():
        for row in recursive:
            for char in row:
                if char not in rooms:
                    raise ValueError(f"Room {name} references undefined room {char}")
    return rooms


def mundane_distances(maps):
    n = len(maps)
    mid = n // 2
    ports = ((0, mid), (mid, n - 1), (n - 1, mid), (mid, 0))
    result = [[INF] * 4 for _ in range(4)]
    for i, start in enumerate(ports):
        if maps[start[0]][start[1]] != ".":
            raise ValueError(f"Room door {i} is blocked")
        dist = {start: 0}
        queue = [start]
        for y, x in queue:
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p = (y + dy, x + dx)
                if (0 <= p[0] < n and 0 <= p[1] < n
                        and maps[p[0]][p[1]] == "." and p not in dist):
                    dist[p] = dist[(y, x)] + 1
                    queue.append(p)
        for j, target in enumerate(ports):
            if i != j:
                result[i][j] = dist.get(target, INF)
    return result


def compose_room(recursive_map, distances):
    n = len(recursive_map)
    mid = n // 2
    node_count = n * n * 4
    graph = [[] for _ in range(node_count)]

    def node(y, x, side):
        return (y * n + x) * 4 + side

    # Paths contained within each child room.
    for y, row in enumerate(recursive_map):
        for x, room_type in enumerate(row):
            d = distances[room_type]
            for a in SIDES:
                for b in SIDES:
                    if a != b and d[a][b] < INF:
                        graph[node(y, x, a)].append((node(y, x, b), d[a][b]))

    # A doorway crossing between adjacent rooms costs one step.
    for y in range(n):
        for x in range(n):
            if x + 1 < n:
                a, b = node(y, x, 1), node(y, x + 1, 3)
                graph[a].append((b, 1)); graph[b].append((a, 1))
            if y + 1 < n:
                a, b = node(y, x, 2), node(y + 1, x, 0)
                graph[a].append((b, 1)); graph[b].append((a, 1))

    # The recursive template's four external doorways align with its central
    # child on each edge. Compute shortest paths between those four ports.
    ports = (
        node(0, mid, 0),
        node(mid, n - 1, 1),
        node(n - 1, mid, 2),
        node(mid, 0, 3),
    )
    result = [[INF] * 4 for _ in range(4)]
    for source_side, source in enumerate(ports):
        dist = [INF] * node_count
        dist[source] = 0
        queue = [(0, source)]
        while queue:
            cost, u = heapq.heappop(queue)
            if cost != dist[u]:
                continue
            for v, weight in graph[u]:
                candidate = cost + weight
                if candidate < dist[v]:
                    dist[v] = candidate
                    heapq.heappush(queue, (candidate, v))
        for target_side, target in enumerate(ports):
            if target_side != source_side:
                result[source_side][target_side] = dist[target]
    return result


def solve(path: Path, expansions: int):
    rooms = parse_rooms(path)
    distances = {name: mundane_distances(mundane)
                 for name, (_, mundane) in rooms.items()}
    # The initial T template is composed once, then once more for each
    # recursive expansion before the final mundane deployment.
    for level in range(expansions + 1):
        distances = {name: compose_room(recursive, distances)
                     for name, (recursive, _) in rooms.items()}
        print(f"composition {level + 1}: {distances['T'][1][3]}")
    return distances["T"][1][3]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("--expansions", type=int, default=8)
    args = parser.parse_args()
    print(solve(args.input, args.expansions))


if __name__ == "__main__":
    main()
