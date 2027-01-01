"""Locate product rewrites with a compact Boolean expression fingerprint."""
import json
from pathlib import Path
import sys
import numpy as np
from numba import njit
from width import OUT, PIN, columns


@njit
def mix(x):
    x = (x ^ (x >> np.uint64(30))) * np.uint64(0xbf58476d1ce4e5b9)
    x = (x ^ (x >> np.uint64(27))) * np.uint64(0x94d049bb133111eb)
    return x ^ (x >> np.uint64(31))


@njit
def mul(x, y):
    # Reserve the low bit for the affine offset. Apply Boolean idempotence.
    one = np.uint64(1)
    a = x & ~one
    b = y & ~one
    result = (x & y & one) ^ (b * (x & one)) ^ (a * (y & one))
    if a == b:
        return result ^ a
    if not a or not b:
        return result
    return result ^ (mix(min(a,b) ^ mix(max(a,b))) & ~one)


@njit
def run(op, a3, b3, c3, a2, b2, a1, bit, cond, seed):
    rng = np.uint64(seed)
    q = np.zeros(900, dtype=np.uint64)
    bits = np.zeros(106024, dtype=np.uint64)
    stack = np.zeros(10000, dtype=np.uint64)
    one = np.uint64(1)
    stack[0] = one
    for j in range(840):
        q[j] = mix(np.uint64(j)+rng) & ~one
    # The E registers carry externally supplied classical inputs.
    for j in range(49140):
        bits[j] = mix(np.uint64(j)+rng+np.uint64(1000000000)) & ~one
    count = np.zeros(6, dtype=np.int64)
    matches = np.zeros((len(a3), 5), dtype=np.int64)
    previous = {}
    live = 0
    top = depth = i1 = i2 = i3 = ib = ic = 0
    for i in range(len(op)):
        code = int(op[i])
        enabled = stack[depth]
        if code >= 128:
            enabled = mul(enabled, bits[cond[ic]])
            ic += 1
        g = code & 127
        if g == 1:
            if code == 129:
                depth += 1
                stack[depth] = enabled
            else:
                depth -= 1
        elif g == 17 or g == 16 or g == 80:
            x = a1[i1]
            i1 += 1
            if g == 80:
                t = bit[ib]
                ib += 1
                v = mix(np.uint64(i)+rng+np.uint64(900)) & ~one
                bits[t] ^= mul(enabled, v ^ bits[t])
                q[x] ^= mul(enabled, q[x])
            elif g == 17:
                q[x] ^= enabled
        elif 32 <= g <= 34:
            x, y = a2[i2], b2[i2]
            i2 += 1
            if g == 33:
                q[y] ^= mul(enabled, q[x])
            if g == 34:
                v = mul(enabled, q[x] ^ q[y])
                q[x] ^= v
                q[y] ^= v
        elif g == 48 or g == 49:
            x, y, z = a3[i3], b3[i3], c3[i3]
            a, b = q[x], q[y]
            prod = mul(a,b)
            kind = 0
            wire = -1
            if not enabled:
                kind = 1
            elif a <= one or b <= one or (a ^ b) <= one:
                kind = 2
            elif g == 48 and (q[z] <= one or (q[z]^a) <= one or (q[z]^b) <= one):
                kind = 3
            elif g == 49:
                key = mul(a & ~one,b & ~one)
                for j in range(900):
                    if j != z and ((q[j] ^ prod) <= one or (q[j] ^ key) <= one):
                        live += 1
                        break
                if key in previous:
                    kind = 4
                    wire = previous[key]
                previous[key] = i3
            if kind:
                matches[top, 0] = i
                matches[top, 1] = i3
                matches[top, 2] = kind
                matches[top, 3] = wire
                matches[top, 4] = int(g)
                top += 1
            count[kind] += 1
            if g == 49:
                q[z] ^= mul(enabled, prod)
            i3 += 1
        elif 64 <= g <= 66:
            t = bit[ib]
            ib += 1
            if g == 66:
                bits[t] ^= enabled
            else:
                bits[t] ^= mul(enabled, bits[t] ^ np.uint64(g-64))
    return matches[:top].copy(), count, live
