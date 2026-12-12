"""Shortest path solver for make.fun bounty
u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6

Reads one directed weighted graph plus queries from the single .in file in
$MAKEFUN_INPUT_DIR (or /input): first line "N M Q", then M lines "u v w",
then Q lines "s t". Writes one answer per query to
$MAKEFUN_OUTPUT_DIR/<id>.out (or /output): the least total weight of a
directed path from s to t, or -1 when t is unreachable.

Method: queries are grouped by source and each distinct source gets one
Dijkstra run (binary heap, exact integer distances, zero weights allowed),
stopping as soon as every target asked from that source is settled. Edges
are stored packed into single integers (weight in the high bits, target
below it: N is at most 25,000, so 15 bits hold a node), which keeps the
inner loop free of tuple unpacking. The distance array is reset through a
touched list, so a source that reaches only a few nodes costs only a few
writes, however large N is.
"""

import heapq
import os
import sys

INF = 10 ** 30


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    n, m, q = nums[0], nums[1], nums[2]
    adj = [[] for _ in range(n)]
    i = 3
    for _ in range(m):
        # Pack edge as weight << 15 | target (target < 25,000 < 2^15).
        adj[nums[i]].append((nums[i + 2] << 15) | nums[i + 1])
        i += 3
    # Group query indices by source.
    by_source = {}
    for qi in range(q):
        s, t = nums[i], nums[i + 1]
        i += 2
        by_source.setdefault(s, []).append((t, qi))
    answers = ["-1"] * q
    dist = [INF] * n
    heappop = heapq.heappop
    heappush = heapq.heappush
    for s, targets in by_source.items():
        # Targets still needing an answer from this source.
        want = {}
        for t, qi in targets:
            if t == s:
                answers[qi] = "0"
            else:
                want.setdefault(t, []).append(qi)
        if not want or not adj[s]:
            continue
        remaining = len(want)
        touched = [s]
        dist[s] = 0
        heap = [(0, s)]
        while heap:
            d, u = heappop(heap)
            if d != dist[u]:
                continue
            if u in want:
                ans = str(d)
                for qi in want.pop(u):
                    answers[qi] = ans
                remaining -= 1
                if remaining == 0:
                    break
            for e in adj[u]:
                v = e & 0x7FFF
                nd = d + (e >> 15)
                if nd < dist[v]:
                    if dist[v] == INF:
                        touched.append(v)
                    dist[v] = nd
                    heappush(heap, (nd, v))
        for x in touched:
            dist[x] = INF
    return "\n".join(answers) + "\n"


def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    if len(sys.argv) >= 3:
        in_path, out_path = sys.argv[1], sys.argv[2]
    else:
        names = [nm for nm in os.listdir(in_dir) if nm.endswith('.in')]
        names.sort()
        in_path = os.path.join(in_dir, names[0])
        stem = names[0][:-3]
        out_path = os.path.join(out_dir, stem + '.out')
    with open(in_path, 'rb') as fh:
        data = fh.read()
    ans = solve(data)
    os.makedirs(os.path.dirname(out_path) or '.', exist_ok=True)
    with open(out_path, 'w') as fh:
        fh.write(ans)


if __name__ == '__main__':
    main()
