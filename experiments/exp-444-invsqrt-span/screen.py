"""Pointwise single-gate span tests for the c821 InvSqrt component."""
import hashlib
import itertools
import json
from pathlib import Path
import random
from collections import Counter

import kickmix as km
import numpy as np

OUT = Path(__file__).resolve().parent
SOURCE = OUT.parent / "exp-419-invsqrt-c821" / "invsqrt.kmb"
PIN = "c821176aab85ad06070ca202c02bc91e0e0747f5c20cdcd89730e6c2b361481e"


def contains(columns, target, mask):
    basis = {}
    for v in columns:
        v &= mask
        while v:
            k = v.bit_length()
            if k not in basis:
                basis[k] = v
                break
            v ^= basis[k]
    v = target & mask
    while v:
        k = v.bit_length()
        if k not in basis:
            return False
        v ^= basis[k]
    return True


def screen(lines, seed):
    n = 131072
    rng = random.Random(seed)
    xs = np.concatenate([np.arange(1, n//2+1), np.random.default_rng(seed).integers(1, 3133452, n//2)])
    ones = (1 << n)-1
    q = [int.from_bytes(np.packbits((xs >> j) & 1, bitorder="little"), "little")
         for j in range(22)] + [0]*14
    initial = q.copy()
    bits = [0]*2000
    stack = [ones]
    counts, hits, inactive = Counter(), [], []
    for i, line in enumerate(lines):
        op, *w = line.split()
        if op == "POP_CONDITION":
            stack.pop()
            continue
        mask = stack[-1]
        if "if" in w:
            mask &= bits[int(w[-1][1:])]
            w = w[:-2]
        if op == "PUSH_CONDITION":
            stack.append(mask)
            continue
        if op in {"APPEND_TO_REGISTER", "REGISTER", "Z_POW", "NEG", "Z", "CZ"}:
            continue
        ids = [int(v[1:]) for v in w]
        if op == "BIT_INVERT":
            bits[ids[0]] ^= mask
            continue
        if op == "HMR":
            x, y = ids
            bits[y] ^= (bits[y] ^ rng.getrandbits(n)) & mask
            q[x] &= ~mask
            continue
        t = ids[-1]
        if op in {"CCX", "CCZ", "CSWAP"}:
            if not mask:
                inactive.append([i, line])
                continue
            counts[op] += 1
            x, y, z = (q[j] for j in ids)
            target = x & y
            columns = [ones, *q]
            if op == "CSWAP":
                target = x & (y ^ z)
            if op == "CCZ":
                target &= z
                # Any contradiction on a subset already excludes a fixed fit.
                # Keep at least 1,500 active shots if possible.
                size = min(n, 4096)
                while size < n and (mask & ((1 << size)-1)).bit_count() < 1500:
                    size *= 2
                subset = mask & ((1 << size)-1)
                small = [v & subset for v in q]
                quad = [a & b for a, b in itertools.combinations(small, 2)]
                if not contains(columns + quad, target, subset):
                    continue
                columns.extend(a & b for a, b in itertools.combinations(q, 2))
            if contains(columns, target, mask):
                hits.append([i, line, mask.bit_count()])
            if op == "CCX":
                q[t] ^= target & mask
            elif op == "CSWAP":
                q[ids[1]] ^= target & mask
                q[t] ^= target & mask
        elif op == "CX":
            q[t] ^= mask & q[ids[0]]
        elif op == "X":
            q[t] ^= mask
        elif op == "SWAP":
            delta = mask & (q[t] ^ q[ids[0]])
            q[t] ^= delta
            q[ids[0]] ^= delta
        else:
            raise ValueError(line)
    if stack != [ones] or q != initial:
        raise ValueError("value replay mismatch")
    return dict(seed=seed, shots=n, active=counts, fits=hits, inactive=inactive)


if __name__ == "__main__":
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != PIN:
        raise ValueError("parent")
    c = km.Circuit.from_file(SOURCE, format="kmb")
    lines = str(c).splitlines()
    report = dict(parent=PIN, b632_references=[line for line in lines if "b632" in line.split()],
                  panels=[screen(lines, seed) for seed in (17, 444)])
    print([(x["active"], x["fits"][:4], len(x["inactive"])) for x in report["panels"]])
    (OUT / "result.json").write_text(json.dumps(report, indent=2) + "\n")
