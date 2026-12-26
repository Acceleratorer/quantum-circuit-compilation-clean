"""Find Toffoli-like gates whose product can be rebuilt for free from values that are live around them.

Removing `CCX a b t` at time j needs the product p = a*b on t by other means. Write D for the set of wires that
must be toggled by p at a time tau so that t alone is toggled at j: CX, SWAP and X just move D around, and D stops
moving at the first gate that uses one of its wires non-linearly, measures it or reads its phase. While D moves,
CNOTs (free) can add any affine function of the other wires, and any product computed in the window can be copied
into D by CNOTs before and after its own gate. So the gate is removable on the simulated inputs if

    p  in  span{1, wires outside D and pairs inside D at any time in the window, products in the window}.

A value can also be carried further back: whenever the wires have affine rank below their number, a linear change of
basis (free) makes room for one more bit. Past the point where D is blocked, the window goes on while there is room.

Measurement outcomes are fixed per trace, so every condition is a constant and the circuit is a straight line over
the inputs. exp-f190 tested only the wires that are live at the gate itself.

    python reuse.py CIRCUIT.kmx [--inputs FILE.npy] [--samples N] [--traces N] [--json OUT]

Without --inputs the inputs are legal invsqrt x; a .npy of uint64 gives the start value of q0, q1, ... per input.
"""
import argparse
import json
import random
import time
from pathlib import Path

import numpy as np

FREE = {"REGISTER", "APPEND_TO_REGISTER", "NEG"}
PAID = {"CCX", "CSWAP", "CCZ"}


def parse(path):
    """Rows as (line, op, qubits or args, own condition bit or None)."""
    rows = []
    for line, text in enumerate(Path(path).read_text().splitlines(), 1):
        tok = text.split()
        if not tok or tok[0].startswith("#"):
            continue
        cond = None
        if "if" in tok:
            k = tok.index("if")
            cond, tok = int(tok[k + 1][1:]), tok[:k]
        rows.append((line, tok[0], tok[1:], cond))
    return rows


def slices(xs, width):
    bits = ((xs[None, :] >> np.arange(width, dtype=np.uint64)[:, None]) & np.uint64(1)).astype(bool)
    return [int.from_bytes(np.packbits(b, bitorder="little"), "little") for b in bits]


def run(rows, q, ones, outcome):
    """Straight-line trace: executed ops as (line, op, wires, undo, product, depth-1 condition bits)."""
    bit, stack, trace, born = {}, [(True, ())], [], {}
    for line, op, args, cond in rows:
        on, bits = stack[-1]
        if cond is not None:
            on, bits = on and bit.get(cond, 0), bits + (cond,)
        if op == "PUSH_CONDITION":
            stack.append((bool(on), bits))
        elif op == "POP_CONDITION":
            stack.pop()
        elif op in FREE:
            continue
        elif op == "BIT_INVERT":  # may or may not run in another trace, so the bit is known only from here on
            b = int(args[0][1:])
            bit[b] = bit.get(b, 0) ^ bool(on)
            born[b] = len(trace) - 1
        elif not on:
            continue
        else:
            w = [int(a[1:]) for a in args if a[0] == "q"]
            undo, prod = (), None
            if op == "X":
                undo = ((w[0], q[w[0]]),)
                q[w[0]] ^= ones
            elif op == "CX":
                undo = ((w[1], q[w[1]]),)
                q[w[1]] ^= q[w[0]]
            elif op == "CCX":
                prod = q[w[0]] & q[w[1]]
                undo = ((w[2], q[w[2]]),)
                q[w[2]] ^= prod
            elif op in ("CSWAP", "SWAP"):
                u, v = w[-2:]
                prod = (q[u] ^ q[v]) & (q[w[0]] if op == "CSWAP" else ones)
                undo = ((u, q[u]), (v, q[v]))
                q[u] ^= prod
                q[v] ^= prod
            elif op == "CCZ":
                prod = q[w[0]] & q[w[1]] & q[w[2]]
            elif op in ("HMR", "R"):
                undo = ((w[0], q[w[0]]),)
                q[w[0]] = 0
                if op == "HMR":
                    b = int(args[1][1:])
                    bit[b] = outcome(line)
                    born[b] = len(trace)
            elif op not in ("Z", "CZ", "Z_POW"):
                raise ValueError((line, op, args))
            trace.append((line, op, w, undo, prod, tuple(born.get(b, -1) for b in bits)))
    return trace


class Span:
    """GF(2) span of bit vectors; `rest` is the target reduced as far as possible."""

    def __init__(self, target):
        self.pivots, self.rest, self.n = {}, target, 0

    def add(self, v):
        piv = self.pivots
        while v:
            k = v.bit_length()
            if k not in piv:
                piv[k] = v
                self.n += 1
                break
            v ^= piv[k]
        r = self.rest
        while r and r.bit_length() in piv:
            r ^= piv[r.bit_length()]
        self.rest = r
        return not r


def moves(op, w, d):
    """D on the other side of a gate (all these maps are their own inverse), or None if the gate blocks it."""
    if op == "CX":
        return d ^ {w[1]} if w[0] in d else d
    if op == "SWAP":
        a, b = w
        return d ^ {a, b} if (a in d) != (b in d) else d
    if op == "X":
        return d
    if op == "CCX":
        return None if w[0] in d or w[1] in d else d
    if op == "CSWAP":
        return None if w[0] in d or (w[1] in d) != (w[2] in d) else d
    return None if any(x in d for x in w) else d  # HMR, R, Z, CZ, CCZ, Z_POW


def rank(q, ones):
    """Affine rank of the wire values: a full rank leaves no room for another bit."""
    piv = {ones.bit_length(): ones}
    for v in q:
        while v:
            k = v.bit_length()
            if k not in piv:
                piv[k] = v
                break
            v ^= piv[k]
    return len(piv) - 1


def window(trace, state, j, limit, ones, room):
    """Search both windows of executed op j; `state` maps wire -> value just before j. Returns (dims, hit, reach)."""
    line, op, w, undo, p, conds = trace[j]
    if not p:
        return 0, ("zero",), (0, 0)
    d0 = frozenset(w[2:] if op == "CCX" else w[1:])
    span = Span(p)

    def add_all(q, d):
        ref = q[min(d)]
        hit = span.add(ones)
        for i, v in enumerate(q):
            hit = span.add(v ^ ref if i in d else v) or hit
        return hit

    if add_all(state, d0):
        return span.n, ("live",), (0, 0)
    reach = [0, 0]
    # Backward: values that existed before j, while D can be pulled back.
    d = d0
    for k in range(j - 1, max(-1, j - 1 - limit), -1):
        _, kop, kw, kundo, kp, _ = trace[k]
        if d is not None:
            d = moves(kop, kw, d)
        if d is None and not room[k]:
            break
        reach[0] = j - k
        new = kp if kop in ("CCX", "CSWAP") else kundo[0][1] if kop in ("HMR", "R") else None
        if new and span.add(new):
            return span.n, ("back", trace[k][0], j - k), tuple(reach)
    # Forward: values that appear after j, while D can be pushed on.
    d = d0
    for k in range(j + 1, min(len(trace), j + 1 + limit)):
        _, kop, kw, _, kp, _ = trace[k]
        d = moves(kop, kw, d)
        if d is None:
            break
        reach[1] = k - j
        if kop in ("CCX", "CSWAP") and kp and span.add(kp):
            return span.n, ("forward", trace[k][0], k - j), tuple(reach)
    return span.n, None, tuple(reach)


def step(q, op, w, undo, p, ones):
    for x, _ in undo:
        if op == "X":
            q[x] ^= ones
        elif op == "CX":
            q[x] ^= q[w[0]]
        elif op in ("HMR", "R"):
            q[x] = 0
        else:
            q[x] ^= p


def scan(rows, width, xs, seed, limit):
    ones = (1 << len(xs)) - 1
    q = slices(xs, width)
    rng = random.Random(seed)
    outcome = (lambda line: seed) if seed in (0, 1) else (lambda line: rng.getrandbits(1))
    trace = run(rows, list(q), ones, outcome)
    # room[k]: there is a spare affine dimension just before executed op k.
    room, r, live = [], rank(q, ones) < len(q), list(q)
    for line, op, w, undo, p, conds in trace:
        room.append(r)
        if op in ("CCX", "CSWAP", "HMR", "R", "CX", "X", "SWAP"):
            step(live, op, w, undo, p, ones)
            if op in ("CCX", "CSWAP", "HMR", "R"):
                r = rank(live, ones) < len(live)
    # Walk forward again so that the live state is at hand for each paid gate.
    hits, stats = {}, []
    for j, (line, op, w, undo, p, conds) in enumerate(trace):
        if op in ("CCX", "CSWAP"):
            n, hit, reach = window(trace, q, j, limit, ones, room)
            stats.append((line, n, reach))
            if hit:
                hits[line] = dict(op=op, wires=w, dims=n, how=hit, after=[j - b for b in conds if b >= 0])
        step(q, op, w, undo, p, ones)
    return trace, hits, stats, sum(room) / len(room)


def inputs(n):
    """Legal x: every small one, both sides of each power of two, then log-uniform and uniform draws."""
    top, rng = 3133452, np.random.default_rng(7)
    edges = [e + d for e in (1 << np.arange(1, 22)).tolist() + [top] for d in range(-64, 65)]
    logs = np.exp(rng.uniform(0, np.log(top), n)).astype(np.int64).tolist()
    seen = dict.fromkeys(x for x in [*range(1, n // 8), *edges, *logs[: n // 2]] if 1 <= x <= top)
    for x in rng.integers(1, top + 1, 2 * n).tolist():
        if len(seen) >= n:
            break
        seen.setdefault(x)
    return np.array(list(seen)[:n], dtype=np.uint64)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("circuit")
    ap.add_argument("--samples", type=int, default=65536)
    ap.add_argument("--traces", type=int, default=4)
    ap.add_argument("--limit", type=int, default=4000)
    ap.add_argument("--json")
    ap.add_argument("--inputs", help="uint64 .npy of start states (bit k on q<k>)")
    a = ap.parse_args()
    rows = parse(a.circuit)
    width = 1 + max(int(t[1:]) for _, _, args, _ in rows for t in args if t[0] == "q" and t[1:].isdigit())
    xs = np.load(a.inputs).astype(np.uint64) if a.inputs else inputs(a.samples)
    found = {}
    for seed in range(a.traces):
        t0 = time.time()
        trace, hits, stats, room = scan(rows, width, xs, seed, a.limit)
        dims = np.array([s[1] for s in stats])
        reach = np.array([s[2] for s in stats])
        print(f"trace {seed}: {len(trace)} executed ops, {len(stats)} paid value gates, {len(hits)} hits, "
              f"window dims median {np.median(dims):.0f} max {dims.max()}, back/forward reach median "
              f"{np.median(reach[:, 0]):.0f}/{np.median(reach[:, 1]):.0f}, max back {reach[:, 0].max()}, "
              f"room at {room:.0%} of ops, {time.time() - t0:.0f} s", flush=True)
        for line, h in hits.items():
            found.setdefault(line, {})[seed] = h
    for line, by in sorted(found.items()):
        print(line, {s: h["how"] for s, h in by.items()}, next(iter(by.values()))["op"])
    if a.json:
        Path(a.json).write_text(json.dumps(found, indent=1))


if __name__ == "__main__":
    main()
