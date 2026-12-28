"""Affine and quadratic relations among the 36 wires at checkpoints of a trace (all outcomes 0 or random).
usage: quad.py CIRCUIT.kmx INPUTS.u64 OUT [seed|-]"""
import sys, random, itertools, numpy as np
sys.path.insert(0, "../exp-c007")
from reuse import parse
rows = parse(sys.argv[1]); xs = np.fromfile(sys.argv[2], dtype=np.uint64)[:4096]
rng = None if sys.argv[4] == "-" else random.Random(int(sys.argv[4]))
n = len(xs); full = (1 << n) - 1
def col(k):
    b = ((xs >> np.uint64(k)) & np.uint64(1)).astype(np.uint8); return int.from_bytes(np.packbits(b, bitorder="little").tobytes(), "little")
w = [col(k) for k in range(36)]
def relations(w):
    """number of independent affine relations, number of quadratic relations, which wires are linear-only in one"""
    piv = {}; aff = quad = 0; rel = []
    items = [(full, "1")] + [(w[i], i) for i in range(36)] + [(w[i] & w[j], (i, j)) for i, j in itertools.combinations(range(36), 2)]
    for k, (v, name) in enumerate(items):
        c = 1 << k
        while v:
            l = v & -v
            if l not in piv: piv[l] = (v, c); break
            v ^= piv[l][0]; c ^= piv[l][1]
        else:
            t = [items[i][1] for i in range(len(items)) if c >> i & 1]
            if k <= 36: aff += 1
            else: quad += 1
            rel.append(t)
    return aff, quad, rel
bit, stack, paid, last = {}, [True], 0, None
out = open(sys.argv[3], "w")
regs = [r for r in rows if r[1] in ("REGISTER",)]
q = lambda a: int(a[1:])
for idx, (line, op, a, cond) in enumerate(rows):
    if op == "POP_CONDITION": stack.pop(); continue
    on = stack[-1] and (cond is None or bit.get(cond, 0))
    if op == "PUSH_CONDITION": stack.append(bool(on)); continue
    if not on: continue
    if op == "X": w[q(a[0])] ^= full
    elif op == "CX": w[q(a[1])] ^= w[q(a[0])]
    elif op == "SWAP": i, j = q(a[0]), q(a[1]); w[i], w[j] = w[j], w[i]
    elif op == "CCX": w[q(a[2])] ^= w[q(a[0])] & w[q(a[1])]; paid += 1
    elif op == "CSWAP":
        c, i, j = map(q, a); d = w[c] & (w[i] ^ w[j]); w[i] ^= d; w[j] ^= d; paid += 1
    elif op == "CCZ": paid += 1
    elif op == "HMR": bit[int(a[1][1:])] = 0 if rng is None else rng.getrandbits(1); w[q(a[0])] = 0
    elif op == "BIT_INVERT": b = int(a[0][1:]); bit[b] = bit.get(b, 0) ^ 1
    if op in ("CCX", "CSWAP") and paid % 6 == 0:
        aff, quad, rel = relations(w)
        small = sorted((r for r in rel if any(isinstance(t, tuple) for t in r)), key=len)[:3]
        print(line, "paid", paid, "zero", sum(v == 0 for v in w), "aff", aff, "quad", quad, small, file=out, flush=True)
