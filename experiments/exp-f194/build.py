"""Synthesize XOR loaders by splitting the address ANF and factoring each low slice."""
from pathlib import Path
import hashlib
from importlib import import_module
import json
import shutil
import sys

import kickmix as km

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
loader = import_module('experiments.exp-f191.search')
audit = import_module('experiments.exp-f193.audit')
OUT = HERE / 'out/dfthcsos'


def anf(values, width):
    table = list(values)
    for b in range(width):
        step = 1 << b
        for i in range(step, len(table)):
            if i & step:
                table[i] ^= table[i ^ step]
    return table


def set_bits(x):
    while x:
        bit = x & -x
        yield bit.bit_length()-1
        x ^= bit


def factor(rows):
    """Yield independent output masks and the high monomials selecting each."""
    basis = {}
    for i, v in enumerate(rows, 1):
        while v:
            pivot = v.bit_length()
            if pivot not in basis:
                basis[pivot] = (v, [i])
                break
            row, indices = basis[pivot]
            indices.append(i)
            v ^= row
    return list(basis.values())


def cache(coeff):
    lines = [f'APPEND_TO_REGISTER q{i} r0' for i in range(11)] + ['REGISTER r0 "selection"']
    for j in range(5):
        lines.extend(f'APPEND_TO_REGISTER q{11+7*j+i} r{j+1}' for i in range(7))
        lines.append(f'REGISTER r{j+1} "word_{j}"')
    wires = {1 << j: j for j in range(11)}
    cleanup = []
    for m in [*range(1, 16), *range(16, len(coeff), 16)]:
        if m in wires:
            continue
        bit = m & -m
        a, b, t = wires[bit], wires[m ^ bit], 46+len(cleanup)
        wires[m] = t
        lines.append(f'CCX q{a} q{b} q{t}')
        cleanup.append((a,b,t))
    assert 46+len(cleanup) <= 128
    return lines, wires, cleanup


def build(values):
    coeff = anf(values, 11)
    lines, wires, cleanup = cache(coeff)
    for m, val in enumerate(coeff):
        if m == 0 or m in wires:
            for j in set_bits(val):
                lines.append(f'CX q{wires[m]} q{11+j}' if m else f'X q{11+j}')
    for low in range(1, 16):
        for val, high in factor(coeff[16+low::16]):
            a, b = wires[low], wires[high[0]*16]
            targets = [11+j for j in set_bits(val)]
            t = targets[0]
            fan = [f'CX q{wires[h*16]} q{b}' for h in high[1:]]
            fan += [f'CX q{t} q{other}' for other in targets[1:]]
            lines.extend(fan + [f'CCX q{a} q{b} q{t}'] + fan[::-1])
    for a,b,t in reversed(cleanup):
        lines.extend([f'HMR q{t} b0', f'CZ q{a} q{b} if b0'])
    return km.Circuit('\n'.join(lines))


def verify_family(builder, out, checks):
    out.mkdir(parents=True, exist_ok=True)
    source = HERE.parent / 'exp-f175/package.json'
    npz = json.loads(source.read_text())['members']['dfthcsos/submission.npz']
    path = ROOT / npz['source']
    assert hashlib.sha256(path.read_bytes()).hexdigest() == npz['expected_sha256']
    shutil.copyfile(path, out / 'submission.npz')
    family = loader.load()
    results = []
    for k, pair in enumerate(loader.paired_states(family)):
        vals = [audit.word(pair, i) ^ audit.word(pair, i+loader.N) for i in range(loader.N)]
        c = builder(vals)
        r = str(c).splitlines()
        assert loader.apply(r, pair, (1 << (2*loader.N))-1) == [
            (x >> loader.N) | ((x & loader.MASK) << loader.N) for x in pair]
        check = audit.audit(r, pair)
        assert check['disagreements'] == 0
        count = c.operation_statistics().num_toffoli_like
        results.append(dict(loader=k, ccx=count, width=c.num_qubits, **check))
        c.to_file(out / f'angle_k_{k}.kmb', format='kmb')
        print(k, count, flush=True)
    print('total',sum(r['ccx'] for r in results))
    checks.write_text(json.dumps(results, indent=2)+'\n')


if __name__ == '__main__':
    verify_family(build, OUT, HERE / 'checks.json')
