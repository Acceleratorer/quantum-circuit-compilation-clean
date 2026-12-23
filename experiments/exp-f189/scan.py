"""Exact affine-rank witnesses for the data wires on fixed measurement branches."""
import hashlib
import json
from pathlib import Path
import random

import kickmix as km
import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / 'exp-f188'
WIDTH = 36
N = 4096


def rank(values, ones):
    pivots = {ones.bit_length(): ones}
    for x in values:
        while x:
            k = x.bit_length()
            if k not in pivots:
                pivots[k] = x
                break
            x ^= pivots[k]
    return len(pivots) - 1


def inputs():
    rng = random.Random(189)
    return np.array(list(range(1, 257)) + [1 << i for i in range(22)]
                    + rng.sample(range(257, 3133453), N-278), dtype=np.uint64)


def scan(rows, mode, xs, inspect=None, inspect_phase=None):
    ones = (1 << len(xs))-1
    bits = ((xs[None, :] >> np.arange(WIDTH, dtype=np.uint64)[:, None]) & 1).astype(bool)
    q = [int.from_bytes(np.packbits(row, bitorder='little'), 'little') for row in bits]
    initial = q.copy()
    classical = [0]*10000
    stack = [True]
    rng = random.Random(189 if mode == 'random' else mode)
    peaks, executed = [], []
    active = False
    checks = 0
    for line, row in enumerate(rows, 1):
        tokens = row.split()
        op = tokens[0]
        yes = stack[-1]
        if 'if' in tokens:
            yes = yes and classical[int(tokens[-1][1:])]
            tokens = tokens[:-2]
        if op == 'PUSH_CONDITION':
            stack.append(yes)
        elif op == 'POP_CONDITION':
            stack.pop()
        elif yes and inspect_phase and op == 'CCZ':
            inspect_phase(line, [int(t[1:]) for t in tokens[1:]], q, ones)
        elif yes and op == 'BIT_INVERT':
            classical[int(tokens[1][1:])] ^= 1
        elif yes and op in ('HMR', 'X', 'CX', 'CCX', 'CSWAP', 'SWAP'):
            a = [int(t[1:]) for t in tokens[1:]]
            if inspect and op in ('CCX', 'CSWAP'):
                inspect(line, op, a, q, ones)
            if op == 'HMR':
                outcome = rng.getrandbits(1) if mode not in ('0', '1') else int(mode)
                classical[a[1]] = outcome
                q[a[0]] = 0
                executed += [f'HMR q{a[0]} b0', f'BIT_STORE{outcome} b0']
            else:
                executed.append(' '.join(tokens))
                if op == 'X':
                    q[a[0]] ^= ones
                elif op == 'CX':
                    q[a[1]] ^= q[a[0]]
                elif op == 'CCX':
                    q[a[2]] ^= q[a[0]] & q[a[1]]
                else:
                    i, j = a[-2:]
                    flip = (q[i] ^ q[j]) & (q[a[0]] if op == 'CSWAP' else ones)
                    q[i] ^= flip
                    q[j] ^= flip
            if inspect is None and op in ('CCX', 'CSWAP', 'HMR'):
                full = rank(q, ones) == WIDTH
                if full and not active:
                    peaks.append([line, None])
                if active and not full:
                    peaks[-1][1] = line
                active = full
        elif op not in ('REGISTER','APPEND_TO_REGISTER','Z','CZ','CCZ','Z_POW','NEG') and yes:
            raise ValueError(row)
        if inspect is None and line in (1562, 11504, 17000, 27000, 31784, len(rows)):
            sim = km.Simulator(batch_size=len(xs), seed=189, debug_print=False, counting_operations=False)
            wires = km.array([km.q(i) for i in range(WIDTH)])
            sim.clear_for_shot()
            sim.write_across_shots(wires, bits)
            sim.do(km.Circuit('\n'.join(executed)))
            observed = [int.from_bytes(np.packbits(r, bitorder='little'), 'little')
                        for r in sim.read_across_shots(wires)]
            assert observed == q
            checks += 1
    assert q == initial and len(stack) == 1 and not active
    return dict(count=len(peaks), lines=sum(b-a for a,b in peaks),
                checks=checks, intervals=peaks)


if __name__ == '__main__':
    path = BASE / 'out/invsqrt.kmb'
    receipt = json.loads((BASE / 'invsqrt.json').read_text())
    assert hashlib.sha256(path.read_bytes()).hexdigest() == receipt['circuit_sha256']
    rows = str(km.Circuit.from_file(path, format='kmb')).splitlines()
    xs = inputs()
    result = dict(samples=len(xs), extra_mean_budget=receipt['toffoli_equivalent']/35, branches={})
    for mode in ('0', '1', 'random'):
        info = scan(rows, mode, xs)
        print(mode, info['count'], info['lines'], info['intervals'][:8])
        intervals = info.pop('intervals')
        assert all(rows[a-1].startswith('CCX ') and rows[b-1].startswith('HMR ') for a,b in intervals)
        info['first'] = intervals[0]
        info['last'] = intervals[-1]
        info['unique_intervals_sha256'] = hashlib.sha256(json.dumps(intervals).encode()).hexdigest()
        result['branches'][mode] = info
        out = HERE / 'out'
        out.mkdir(exist_ok=True)
        (out / f'{mode}.json').write_text(json.dumps(intervals))
    (HERE / 'results.json').write_text(json.dumps(result, indent=2)+'\n')
