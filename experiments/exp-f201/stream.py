"""Enumerate encodings of three bits on four wires up to free linear gates."""

import sys
from collections import deque
from functools import lru_cache
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import shortest_path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "exp-f197"))
from inspect_cache import parse


def span(vs):
    s = [0]
    for x in vs:
        s.extend([v ^ x for v in s])
    return tuple(sorted(s))


def edges(s):
    # A CCX changes one basis element, preserving its complementary hyperplane.
    for d in range(1, 16):
        fixed = [x for i, x in enumerate(s) if (i & d).bit_count() % 2 == 0]
        old = s[d & -d]
        for a, b in combinations(fixed[1:], 2):
            new = old ^ (a & b)
            if new in s:
                continue
            yield tuple(sorted(fixed + [v ^ new for v in fixed])), (a, b, old)


def graph():
    start = span([170, 204, 240, 136])
    ids = {start: 0}
    todo = deque([start])
    adj = []
    while todo:
        s = todo.popleft()
        row = {}
        for t, op in edges(s):
            if t not in ids:
                ids[t] = len(ids)
                todo.append(t)
            row[ids[t]] = op
        adj.append(row)
    return list(ids), adj


def low(x):
    return sum(
        (
            sum(
                (x >> w & 1)
                for w, v in zip([0, 1, 2, 17, 24, 31, 47], [1, 2, 4, 3, 5, 6, 7])
                if l & v == v
            )
            % 2
        )
        << l
        for l in range(8)
    )


def blocks(rows):
    g, _ = parse(rows)
    groups = []
    fresh = True
    for i, (_, a, b, t) in enumerate(g):
        if t >= 46:
            fresh = True
        else:
            if fresh:
                groups.append([])
            groups[-1].append((i, low(a), low(b)))
            fresh = False
    return groups


@lru_cache(None)
def network():
    states, adj = graph()
    u, v = zip(*[(i, j) for i, row in enumerate(adj) for j in row])
    mat = csr_matrix((np.ones(len(u)), (u, v)), shape=(len(states),) * 2)
    dist, pred = shortest_path(
        mat, directed=True, unweighted=True, return_predecessors=True
    )
    assert np.all(np.isfinite(dist))
    return states, adj, dist.astype(int), pred


@lru_cache(None)
def valid(a, b):
    return np.array(
        [i for i, s in enumerate(network()[0]) if a in s and b in s], dtype=int
    )


def route(groups):
    states, _adj, dist, pred = network()
    path = []
    cur = 0

    def move(t):
        nonlocal cur
        steps = []
        while t != cur:
            steps.append(t)
            t = int(pred[cur, t])
        for v in reversed(steps):
            path.append(("move", cur, v))
            cur = v

    for row in groups:
        todo = []
        for j, a, b in row:
            if len(valid(a, b)):
                todo.append((j, a, b, "both"))
            else:
                todo.extend([(j, a, 0, "left"), (j, 0, b, "right")])
        while todo:
            count = np.zeros(len(states), dtype=int)
            for j, a, b, side in todo:
                count[valid(a, b)] += 1
            t = int(np.argmax(np.where(count, count * 100 / (0.1 + dist[cur]), -1)))
            move(t)
            for op in todo.copy():
                j, a, b, _side = op
                if a in states[t] and b in states[t]:
                    path.append(("emit", op))
                    todo.remove(op)
        path.append(("end",))
    move(0)
    return path


def optimize(path):
    _states, _adj, dist, pred = network()
    ids = np.array([0])
    costs = np.array([0])
    history = []
    for op in [*path, ("finish",)]:
        if op[0] == "move":
            continue
        if op[0] == "end":
            history.append((op, None, None))
            continue
        if op[0] == "finish":
            targets = np.array([0])
        else:
            _, a, b, _ = op[1]
            targets = valid(a, b)
        table = costs[:, None] + dist[np.ix_(ids, targets)]
        history.append((op, ids, table.argmin(axis=0)))
        ids, costs = targets, table.min(axis=0)
    result = []
    k = 0
    for op, ids, idx in reversed(history):
        if op[0] == "end":
            result.append(op)
            continue
        if op[0] != "finish":
            result.append(op)
        t = int(targets[k])
        k = idx[k]
        cur = int(ids[k])
        while t != cur:
            u = int(pred[cur, t])
            result.append(("move", u, t))
            t = u
        targets = ids
    return result[::-1]


HIGH = [*range(3, 11), *range(47, 128)]
HIGH_MASK = ~(((1 << 48) - 1) ^ 2040)


def schedule(rows):
    from importlib import import_module

    p = import_module("experiments.exp-f197.build")
    gates, out = parse(rows)
    q = [1 << i for i in range(11)] + [0] * 117
    cuts = {}
    snapshots = {}
    j = 0
    for l, row in enumerate(rows):
        op, *args = row.split()
        if op not in ["CCX", "CX", "HMR"]:
            continue
        x, y, *_rest = [int(v[1:]) for v in args]
        if op == "CX" and x in HIGH and y in HIGH:
            q[y] ^= q[x]
        if op == "HMR":
            q[x] = 0
        if op == "CCX":
            _, a, b, t = gates[j]
            if t >= 47:
                assert not q[t] and q[x] == a and q[y] == b
                q[t] = 1 << (47 + j)
                if j >= 81:
                    basis = {}
                    for i in HIGH:
                        p.insert(basis, q[i], 1 << i)
                    cuts[l] = basis
                    snapshots[l] = q.copy()
            j += 1
    windows = {}
    for j, (_, a, b, t) in enumerate(gates):
        if t >= 46:
            continue
        windows[j] = {}
        for l, basis in cuts.items():
            u = p.insert(basis.copy(), a & HIGH_MASK)
            v = p.insert(basis.copy(), b & HIGH_MASK)
            if u is not None and v is not None:
                windows[j][l] = (u, v)
        assert windows[j]
    return gates, out, windows, snapshots
