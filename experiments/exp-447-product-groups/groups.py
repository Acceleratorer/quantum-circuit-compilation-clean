"""Compare product factors and output directions across the pinned V7 circuit."""
import sys
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from numba import njit

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent / "exp-446-dqi-width"))
from repeat import mix, mul
from width import PIN, columns


@njit
def factors(op, a3, b3, c3, a2, b2, a1, bit, cond, seed):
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
    result = np.zeros((len(a3), 4), dtype=np.uint64)
    depth = i1 = i2 = i3 = ib = ic = 0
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
            if g == 49:
                result[i3, 0] = a & ~one
                result[i3, 1] = b & ~one
                result[i3, 2] = enabled
                result[i3, 3] = i
                q[z] ^= mul(enabled, prod)
            i3 += 1
        elif 64 <= g <= 66:
            t = bit[ib]
            ib += 1
            if g == 66:
                bits[t] ^= enabled
            else:
                bits[t] ^= mul(enabled, bits[t] ^ np.uint64(g-64))
    return result


@njit
def directions(op, a3, b3, c3, a2, b2, a1, seed, relax):
    # Reverse linear propagation. Every observed coordinate gets a fresh
    # label, so XORs of columns can be tested for joint invisibility.
    obs = np.zeros(900, dtype=np.uint64)
    for j in range(900):
        obs[j] = mix(np.uint64(j+seed))
    out = np.zeros(len(a3), dtype=np.uint64)
    i3, i2, i1, depth = len(a3), len(a2), len(a1), 0
    for i in range(len(op)-1, -1, -1):
        code = op[i]
        g = code & 127
        conditional = depth != 0 or code >= 128
        base = np.uint64(1000+seed+3*i)
        if g == 1:
            depth += 1 if code == 1 else -1
        elif g == 16 or g == 17 or g == 80:
            i1 -= 1
            x = a1[i1]
            if g == 80:
                if not conditional:
                    obs[x] = np.uint64(0)
                if conditional or not relax:
                    obs[x] ^= mix(base)
            if g == 16 and not relax:
                obs[x] ^= mix(base)
        elif 32 <= g <= 34:
            i2 -= 1
            x, y = a2[i2], b2[i2]
            if g == 33:
                if conditional:
                    obs[x] ^= mix(base)
                else:
                    obs[x] ^= obs[y]
            elif g == 34:
                if conditional:
                    tag = mix(base)
                    obs[x] ^= tag
                    obs[y] ^= tag
                else:
                    obs[x], obs[y] = obs[y], obs[x]
            elif not relax:
                obs[x] ^= mix(base)
                obs[y] ^= mix(base+np.uint64(1))
        elif g == 48 or g == 49:
            i3 -= 1
            x, y, z = a3[i3], b3[i3], c3[i3]
            if g == 49:
                out[i3] = obs[z]
            if g == 49 or not relax:
                obs[x] ^= mix(base)
                obs[y] ^= mix(base+np.uint64(1))
                if g == 48:
                    obs[z] ^= mix(base+np.uint64(2))
    return out


def analyze(data, obs):
    planes = defaultdict(list)
    by_out = Counter()
    contact = {}
    candidates = []
    for i in np.flatnonzero(data[:,2]):
        a,b,guard,_ = map(int, data[i])
        y = int(obs[i])
        by_out[guard,y] += 1
        plane = tuple(sorted((a,b,a^b)))
        planes[guard,plane].append(int(i))
        if y:
            for f in plane:
                key = guard,y,f
                if key in contact:
                    candidates.append([contact[key],int(i)])
                contact[key] = int(i)
    free = []
    repeated = []
    for group in planes.values():
        if len(group)>1:
            repeated.append(len(group))
        basis = {}
        for i in group:
            v = int(obs[i])
            indices = {i}
            while v:
                k = v.bit_length()
                if k not in basis:
                    basis[k] = (v,indices)
                    break
                u, prior = basis[k]
                v ^= u
                indices ^= prior
            if not v:
                free.append(sorted(indices))
    return dict(active=int(np.count_nonzero(data[:,2])), repeated_planes=dict(Counter(repeated)),
                repeated_output_sizes=dict(Counter(n for (_,y),n in by_out.items() if n>1 and y)),
                invisible=len(free), invisible_examples=free[:10],
                shared_factors=len(candidates), factor_examples=candidates[:10])


def main(member):
    tables = list(columns(Path(member)))
    results = []
    for seed in (447, 9447):
        data = factors(*tables, seed)
        report = {}
        for relax in (False, True):
            obs = directions(*tables[:7], seed, relax)
            r = analyze(data, obs)
            report["relaxed" if relax else "strict"] = r
            print(seed, relax, r, flush=True)
        results.append(report)
    if results[0] != results[1]:
        raise ValueError("inconsistent labels")
    (OUT/"result.json").write_text(json.dumps(dict(parent=PIN, **results[0]), indent=2)+"\n")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python groups.py PATH_TO_dqi.kmb")
    main(sys.argv[1])
