#!/usr/bin/env python3
"""Fastest-path solver for the make.fun "Shortest Path Blitz" bounty.

Reads one case from /input/<id>.in and writes one answer per query to
/output/<id>.out (MAKEFUN_OUTPUT_DIR stands in for /output when set, and
MAKEFUN_INPUT_DIR for /input, e.g. for local testing).

Input: first line N M Q, then M lines "u v w" (directed edge u -> v of
weight w), then Q lines "s t" (query).  Answer per query: the least total
weight of a directed path from s to t, or -1 if t is unreachable from s.
Weights are integers 0..10^12, so path totals can pass 2**53: all math is
exact Python ints, never floats.  A query with s == t answers 0.

Method: Dijkstra with a binary heap, run once per distinct source, and
stopped as soon as every target asked from that source is settled.
Queries are grouped by source first, so repeated pairs cost nothing extra.
Distance storage is one list reused across sources: nodes whose distance
was touched during a run are recorded and reset to infinity afterwards,
which avoids allocating a fresh N-length list for every source (the hidden
"many sources" test has hundreds of them).  Infinity is 1 << 62, far above
any possible path total (at most (N-1) * 10**12 < 2.5 * 10**16).

Standard library only.  No network, no standard input/output.
"""

import os
from heapq import heappop, heappush

INF = 1 << 62


def solve(data):
    """Return the answer lines for one case given as raw input bytes."""
    nums = list(map(int, data.split()))
    n, m, q = nums[0], nums[1], nums[2]
    pos = 3

    adj = [[] for _ in range(n)]
    for _ in range(m):
        u, v, w = nums[pos], nums[pos + 1], nums[pos + 2]
        pos += 3
        adj[u].append((v, w))

    # Group queries by source: source -> {target: [query indices]}.
    by_source = {}
    for qi in range(q):
        s, t = nums[pos], nums[pos + 1]
        pos += 2
        targets = by_source.get(s)
        if targets is None:
            by_source[s] = {t: [qi]}
        elif t in targets:
            targets[t].append(qi)
        else:
            targets[t] = [qi]

    answers = [-1] * q
    if m == 0:
        # No edges at all: only s == t is reachable, with distance 0.
        for src, targets in by_source.items():
            if src in targets:
                for qi in targets[src]:
                    answers[qi] = 0
        return "\n".join(str(a) for a in answers)
    dist = [INF] * n
    touched = []

    for src, targets in by_source.items():
        remaining = len(targets)
        dist[src] = 0
        touched.append(src)
        heap = [(0, src)]
        push = heappush
        pop = heappop
        while heap and remaining:
            d, u = pop(heap)
            if d != dist[u]:
                continue
            idxs = targets.get(u)
            if idxs is not None:
                for qi in idxs:
                    answers[qi] = d
                remaining -= 1
                if remaining == 0:
                    break
            du = d
            for v, w in adj[u]:
                nd = du + w
                if nd < dist[v]:
                    if dist[v] == INF:
                        touched.append(v)
                    dist[v] = nd
                    push(heap, (nd, v))
        for node in touched:
            dist[node] = INF
        del touched[:]

    return "\n".join(str(a) for a in answers)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    in_name = None
    for name in os.listdir(in_dir):
        if name.endswith(".in"):
            in_name = name
            break
    if in_name is None:
        in_name = sorted(os.listdir(in_dir))[0]
    with open(os.path.join(in_dir, in_name), "rb") as f:
        data = f.read()
    out = solve(data)
    os.makedirs(out_dir, exist_ok=True)
    out_name = in_name[:-3] + ".out" if in_name.endswith(".in") else in_name + ".out"
    with open(os.path.join(out_dir, out_name), "w", encoding="utf-8", newline="\n") as f:
        f.write(out)


if __name__ == "__main__":
    main()
