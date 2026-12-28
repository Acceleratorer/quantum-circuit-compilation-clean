"""Cheapest schedule to compute carries k1..n in order and erase them, with A wires.
Erasing k is free if k-1 is alive (or k=1); otherwise, with probability 1/2, k-1 must be rebuilt from
the alive carries: cost = carries in the gap. Rebuilding uses spare wires: gap <= A - alive + 1.
The top gate needs k_n alive. Dijkstra over (next, alive set)."""
import heapq, sys
def solve(n, A):
    start = (1, frozenset()); dist = {start: 0}; pq = [(0, 1, (), start)]
    while pq:
        d, _, path, (nx, al) = heapq.heappop(pq)
        if d > dist[(nx, al)]: continue
        if nx > n and not al: return d, path
        moves = []
        if nx <= n and len(al) < A and (nx == 1 or nx - 1 in al):
            moves.append(((nx + 1, al | {nx}), 0, f"+{nx}"))
        for k in al:
            if nx <= n and k == nx - 1: continue      # still needed for the next carry
            p = k - 1; gap = 0
            while p >= 1 and p not in al: gap += 1; p -= 1
            if gap > A - len(al) + 1: continue
            moves.append(((nx, al - {k}), gap / 2, f"-{k}" + (f"(+{gap / 2})" if gap else "")))
        for s, c, m in moves:
            if d + c < dist.get(s, 1e9):
                dist[s] = d + c; heapq.heappush(pq, (d + c, id(s), path + (m,), s))
for A in (3, 4, 5, 6, 7):
    d, p = solve(7, A); print(A, d, " ".join(p))
