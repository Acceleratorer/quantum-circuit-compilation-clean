"""Affine relations among the 36 wires at every op of a line range, per trace.
usage: spare.py CIRCUIT.kmx INPUTS.u64 FIRST LAST seed|-  -> prints runs of lines with their min relations"""
import sys, random, numpy as np
sys.path.insert(0, "../exp-c007")
from reuse import parse
rows = parse(sys.argv[1]); xs = np.fromfile(sys.argv[2], dtype=np.uint64)[:2048]
lo, hi = int(sys.argv[3]), int(sys.argv[4]); rng = None if sys.argv[5] == "-" else random.Random(int(sys.argv[5]))
n = len(xs); full = (1 << n) - 1
w = [int.from_bytes(np.packbits(((xs >> np.uint64(k)) & np.uint64(1)).astype(np.uint8), bitorder="little").tobytes(), "little") for k in range(36)]
def rel(w):
    piv = {}; r = 0
    for v in [full] + w:
        while v:
            l = v & -v
            if l not in piv: piv[l] = v; break
            v ^= piv[l]
        else: r += 1
    return r
q = lambda a: int(a[1:]); bit, stack = {}, [True]; out = []
for line, op, a, cond in rows:
    if line > hi: break
    if op == "POP_CONDITION": stack.pop(); continue
    on = stack[-1] and (cond is None or bit.get(cond, 0))
    if op == "PUSH_CONDITION": stack.append(bool(on)); continue
    if on:
        if op == "X": w[q(a[0])] ^= full
        elif op == "CX": w[q(a[1])] ^= w[q(a[0])]
        elif op == "SWAP": i, j = q(a[0]), q(a[1]); w[i], w[j] = w[j], w[i]
        elif op == "CCX": w[q(a[2])] ^= w[q(a[0])] & w[q(a[1])]
        elif op == "CSWAP":
            c, i, j = map(q, a); d = w[c] & (w[i] ^ w[j]); w[i] ^= d; w[j] ^= d
        elif op == "HMR": bit[int(a[1][1:])] = 0 if rng is None else rng.getrandbits(1); w[q(a[0])] = 0
        elif op == "BIT_INVERT": b = int(a[0][1:]); bit[b] = bit.get(b, 0) ^ 1
    if line >= lo: out.append((line, rel(w)))
# runs
cur = None
for line, r in out:
    if cur and cur[2] == r: cur[1] = line
    else:
        if cur: print(*cur)
        cur = [line, line, r]
print(*cur)
