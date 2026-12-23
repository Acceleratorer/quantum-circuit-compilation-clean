"""Reject affine/Clifford substitutions using a deterministic subdomain of V6."""
import hashlib
import itertools
import json
from pathlib import Path

import numpy as np
from kickmix import Circuit, Simulator, q as qubit

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).parent
V6 = ROOT / 'tmp/v6.kmb'


def in_span(value, vectors):
    basis = {}
    for v in vectors:
        while v:
            i = v.bit_length()
            if i not in basis:
                basis[i] = v
                break
            v ^= basis[i]
    while value:
        i = value.bit_length()
        if i not in basis:
            return False
        value ^= basis[i]
    return True


def inputs():
    # Sparse inputs include every low-degree interaction and each leading bit.
    xs = [sum(1 << j for j in bits) for n in range(1, 5)
          for bits in itertools.combinations(range(22), n)
          if sum(1 << j for j in bits) <= 3133452]
    q = [sum(1 << i for i, x in enumerate(xs) if x & (1 << j))
         for j in range(22)] + [0] * 14
    f = [sum(1 << i for i, x in enumerate(xs) if x < 4**j) for j in range(11)]
    q[25], q[26], q[28], q[29] = f[6], f[7], f[2] ^ f[4] ^ f[8], f[3]
    q[31], q[32], q[33] = f[1] ^ f[5], f[10], f[9]
    return q, (1 << len(xs)) - 1


def check_prefix(lines, out):
    wires, ones = inputs()
    n = ones.bit_length()
    packed = [v.to_bytes((n + 7) // 8, 'little') for v in wires]
    bits = np.unpackbits(np.frombuffer(b''.join(packed), dtype=np.uint8).reshape(36, -1),
                         axis=1, bitorder='little')[:, :n].astype(bool)
    path = out / 'prefix.kmx'
    path.write_text('\n'.join(lines) + '\n')
    circuit = Circuit.from_file(str(path))
    ids = [qubit(i) for i in range(36)]
    for seed in (0, 1):
        sim = Simulator(batch_size=n, seed=seed)
        sim.write_across_shots(ids[:22], bits[:22].copy())
        sim.do(circuit)
        np.testing.assert_array_equal(sim.read_across_shots(ids), bits)


def screen(lines):
    q, ones = inputs()
    # Neither phase gates nor measurement outcomes change the other wire values.
    # Fork only on classical bits that steer a non-phase operation or a block.
    steering = {s.split()[-1] for s in lines if ' if ' in s
                and s.split()[0] not in ('Z', 'CZ', 'CCZ')}
    seen = {}
    paths = [(q, set(), [True])]
    for offset, line in enumerate(lines):
        body, _, guard = line.partition(' if ')
        op, *args = body.split()
        w = [int(a[1:]) for a in args if a.startswith('q')]
        extra = []
        for q, b, stack in paths:
            active = stack[-1] and (not guard or guard in b or guard not in steering)
            if op == 'PUSH_CONDITION':
                stack.append(active)
            elif op == 'POP_CONDITION':
                stack.pop()
            elif active:
                if op in ('CCX', 'CCZ'):
                    key = (offset, tuple(q))
                    if key not in seen:
                        wires = set(q)
                        if op == 'CCX':
                            wires = set(q[:w[-1]] + q[w[-1]+1:])
                        target = q[w[0]] & q[w[1]]
                        terms = [ones, *wires]
                        if op == 'CCZ':
                            target &= q[w[2]]
                            terms.extend(a & c for a, c in itertools.combinations(wires, 2))
                        seen[key] = in_span(target, terms)
                if op == 'HMR':
                    q[w[0]] = 0
                    bit = args[-1]
                    b.discard(bit)
                    if bit in steering:
                        extra.append((q.copy(), b | {bit}, stack.copy()))
                elif op == 'BIT_INVERT':
                    b.symmetric_difference_update([args[0]])
                elif op == 'SWAP':
                    i, j = w
                    q[i], q[j] = q[j], q[i]
                elif op in ('X', 'CX', 'CCX'):
                    v = ones
                    for j in w[:-1]:
                        v &= q[j]
                    q[w[-1]] ^= v
                elif op not in ('Z', 'CZ', 'CCZ', 'Z_POW'):
                    raise ValueError(line)
        paths.extend(extra)
    if any(any(q[22:]) or stack != [True] for q, _, stack in paths):
        raise ValueError('unclean tail')
    return dict(inputs=ones.bit_length(), paths=len(paths), contexts=len(seen),
                gates=len({i for i, _ in seen}),
                possible_offsets=[i for (i, _), ok in seen.items() if ok])


if __name__ == '__main__':
    digest = hashlib.sha256(V6.read_bytes()).hexdigest()
    if digest != '5091a7c4db40bbcc553773503e8f5bab0498a99d95124fd73b14287022051883':
        raise ValueError('wrong input')
    out = HERE / 'out'
    out.mkdir(exist_ok=True)
    Circuit.from_file(str(V6)).to_file(str(out / 'v6.kmx'))
    lines = (out / 'v6.kmx').read_text().splitlines()
    start = lines.index('HMR q31 b2310')
    check_prefix(lines[:start], out)
    result = screen(lines[start:])
    result['prefix_seeds'] = [0, 1]
    result['sha256'] = digest
    print(json.dumps(result, indent=2))
