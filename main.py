"""32 Road Networks: fastest Python shortest paths.

Reads T directed weighted maps from the single file in /input and writes
one line per map to the matching file in /output: how many nodes are
reachable from the nearest hub, and the sum of their shortest distances.
MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR override the directories; with no
input file mounted the brief's stdin sample is answered on stdout.

Frontier choice is driven by the longest road actually present in a map:
all-zero maps collapse to a plain reachability walk, short-road maps run
a bucketed Dial frontier (the heap only ever holds distinct distances,
nodes sharing a distance settle together), and long-road maps run a
packed-integer binary heap.  Only C accelerator modules are imported
(_heapq, _collections), so no Python standard-library module is compiled
on the grader's read-only filesystem.
"""

import os
import sys
from _collections import deque
from _heapq import heapify, heappop, heappush

WMASK = 1048575  # road lengths fit in 20 bits (<= 10^6)


def reach(adj, hubs, n):
    """All roads have length 0: every reachable node is at distance 0."""
    seen = bytearray(n)
    stack = []
    for h in hubs:
        if not seen[h]:
            seen[h] = 1
            stack.append(h)
    count = 0
    while stack:
        u = stack.pop()
        count += 1
        for e in adj[u]:
            v = e >> 20
            if not seen[v]:
                seen[v] = 1
                stack.append(v)
    return count, 0


def zero_one(adj, hubs, n):
    dist = [-1] * n
    dq = deque()
    for h in hubs:
        if dist[h] < 0:
            dist[h] = 0
            dq.append(h)
    while dq:
        u = dq.popleft()
        d = dist[u]
        for e in adj[u]:
            v = e >> 20
            w = e & WMASK
            nd = d + w
            dv = dist[v]
            if dv < 0 or nd < dv:
                dist[v] = nd
                if w:
                    dq.append(v)
                else:
                    dq.appendleft(v)
    count = 0
    total = 0
    for d in dist:
        if d >= 0:
            count += 1
            total += d
    return count, total


def dial(adj, hubs, n):
    """Bucketed frontier: heap holds distinct distances only."""
    dist = [-1] * n
    first = []
    for h in hubs:
        if dist[h] < 0:
            dist[h] = 0
            first.append(h)
    buckets = {0: first}
    heap = [0]
    count = 0
    total = 0
    while heap:
        d = heappop(heap)
        for u in buckets.pop(d, ()):
            if dist[u] != d:
                continue
            count += 1
            total += d
            for e in adj[u]:
                v = e >> 20
                nd = d + (e & WMASK)
                dv = dist[v]
                if dv < 0 or nd < dv:
                    dist[v] = nd
                    b = buckets.get(nd)
                    if b is None:
                        buckets[nd] = [v]
                        heappush(heap, nd)
                    else:
                        b.append(v)
        if count == n:
            break
    return count, total


def heap_dijkstra(adj, hubs, n):
    """Packed-integer heap entries: distance << 13 | node (n <= 5000)."""
    dist = [-1] * n
    heap = []
    for h in hubs:
        if dist[h] < 0:
            dist[h] = 0
            heap.append(h)
    heapify(heap)
    count = 0
    total = 0
    while heap:
        key = heappop(heap)
        d = key >> 13
        u = key & 8191
        if d != dist[u]:
            continue
        count += 1
        total += d
        if count == n:
            break
        for e in adj[u]:
            v = e >> 20
            nd = d + (e & WMASK)
            dv = dist[v]
            if dv < 0 or nd < dv:
                dist[v] = nd
                heappush(heap, (nd << 13) | v)
    return count, total


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 1
    out = []
    for _ in range(nums[0]):
        n, m, s = nums[pos], nums[pos + 1], nums[pos + 2]
        pos += 3
        hubs = nums[pos:pos + s]
        pos += s
        hubset = set(hubs)
        adj = [[] for _ in range(n)]
        wmax = 0
        end = pos + 3 * m
        for u, v, w in zip(nums[pos:end:3], nums[pos + 1:end:3],
                           nums[pos + 2:end:3]):
            # Self-loops never help; a road into a hub can never beat
            # the hub's own distance 0.
            if u != v and v not in hubset:
                adj[u].append((v << 20) | w)
                if w > wmax:
                    wmax = w
        pos = end
        if wmax == 0:
            count, total = reach(adj, hubs, n)
        elif wmax == 1:
            count, total = zero_one(adj, hubs, n)
        elif wmax <= 256:
            count, total = dial(adj, hubs, n)
        else:
            count, total = heap_dijkstra(adj, hubs, n)
        out.append(f"{count} {total}")
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
    except OSError:
        names = []
    if not names:
        sys.stdout.write(solve(sys.stdin.buffer.read()))
        return
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        answer = solve(fh.read())
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
        fh.write(answer)


if __name__ == "__main__":
    main()
