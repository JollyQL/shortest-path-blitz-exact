"""Exact directed shortest paths for many queries on one graph.

Queries are grouped by source, so each distinct source costs one
Dijkstra run (binary heap, exact integer weights, zero weights and
parallel edges included) instead of one run per query. A run stops
as soon as every target asked from that source has been settled.
The distance array is allocated once and only the nodes a run
touched are reset afterwards, which keeps the many-sources /
small-components shape cheap. Repeated query pairs are answered
from the same settled distances.
"""

import os
from heapq import heappop, heappush

INF = 1 << 62


def solve(nums):
    n, m, q = nums[0], nums[1], nums[2]
    adj = [[] for _ in range(n)]
    pos = 3
    for _ in range(m):
        adj[nums[pos]].append((nums[pos + 1], nums[pos + 2]))
        pos += 3

    # Group query indices by source; remember each source's targets.
    by_source = {}
    for qi in range(q):
        s, t = nums[pos], nums[pos + 1]
        pos += 2
        entry = by_source.get(s)
        if entry is None:
            by_source[s] = entry = ([], set())
        entry[0].append((qi, t))
        entry[1].add(t)

    answers = [0] * q
    dist = [INF] * n
    pop, push = heappop, heappush
    for source, (queries, targets) in by_source.items():
        remaining = len(targets)
        touched = [source]
        dist[source] = 0
        heap = [(0, source)]
        settled = {}
        while heap and remaining:
            d, u = pop(heap)
            if d != dist[u]:
                continue
            if u in targets:
                settled[u] = d
                remaining -= 1
                if not remaining:
                    break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    if dist[v] == INF:
                        touched.append(v)
                    dist[v] = nd
                    push(heap, (nd, v))
        for qi, t in queries:
            answers[qi] = settled.get(t, -1)
        for node in touched:
            dist[node] = INF
    return answers


def main():
    name = next(f for f in os.listdir("/input") if f.endswith(".in"))
    with open("/input/" + name, "rb") as f:
        nums = list(map(int, f.read().split()))
    answers = solve(nums)
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + name[:-3] + ".out", "w", encoding="utf-8") as f:
        f.write("\n".join(map(str, answers)) + "\n")


if __name__ == "__main__":
    main()
