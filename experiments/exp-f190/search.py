"""Seek linear replacements for a product on the legal input domain."""
import hashlib
from importlib import import_module
import json
from pathlib import Path
import sys

import kickmix as km
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sim = import_module('experiments.exp-f189.scan')


def reduce_product(op, a, q, ones):
    u, v, w = a
    swap = op == 'CSWAP'
    product = q[u] & (q[v] ^ q[w] if swap else q[v])
    basis = {}
    for i, val in enumerate([*q, ones]):
        if i == w:
            continue
        mask = 1 << i
        if swap and i == v:
            val ^= q[w]
            mask |= 1 << w
        while val:
            pivot = val.bit_length()
            if pivot not in basis:
                basis[pivot] = val, mask
                break
            value, expr = basis[pivot]
            val ^= value
            mask ^= expr
    result = 0
    while product:
        pivot = product.bit_length()
        if pivot not in basis:
            return None
        value, expr = basis[pivot]
        product ^= value
        result ^= expr
    return result


def main():
    source = sim.BASE / 'out/invsqrt.kmb'
    receipt = json.loads((sim.BASE / 'invsqrt.json').read_text())
    assert hashlib.sha256(source.read_bytes()).hexdigest() == receipt['circuit_sha256']
    rows = str(km.Circuit.from_file(source, format='kmb')).splitlines()
    sites = {i for i, r in enumerate(rows, 1) if r.startswith(('CCX ', 'CSWAP '))}
    reject, seen, matches = set(), set(), {}

    def inspect(i, op, a, q, ones):
        if i in reject:
            return
        seen.add(i)
        mask = reduce_product(op, a, q, ones)
        if mask is None:
            reject.add(i)
            matches.pop(i, None)
        else:
            matches[i] = mask

    xs = sim.inputs()
    result = dict(sites=len(sites), runs=[])
    for mode in ['0', '1', 'random', *range(190, 900)]:
        if mode == 350:
            xs = sim.inputs()
        if mode == 190:
            xs = np.random.default_rng(190).integers(1, 3133453, 32768, dtype=np.uint64)
        sim.scan(rows, mode, xs, inspect)
        if len(result['runs']) < 4 or len(seen) != result['runs'][-1]['seen'] or len(reject) != result['runs'][-1]['rejected']:
            result['runs'].append(dict(mode=mode, seen=len(seen), rejected=len(reject), fits=len(matches)))
        if reject == sites:
            break
    result.update(last_mode=mode, unseen=sorted(sites-seen), fits=matches)
    print(result['runs'][:5], result['runs'][-1], list(matches.items())[:15], result['unseen'][:20])
    (HERE / 'results.json').write_text(json.dumps(result, indent=2)+'\n')


if __name__ == '__main__':
    main()
