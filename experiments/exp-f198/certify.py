"""Symbolically certify arbitrary XOR words and all HMR signs on every valid address."""
from pathlib import Path
from importlib import import_module
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
m = import_module('experiments.exp-f191.search')


def certify(rows, expected):
    addr = [sum(((x >> i) & 1) << x for x in range(m.N)) for i in range(11)]
    initial = addr + [1 << (m.N+i) for i in range(35)] + [0]*82
    q = initial.copy()
    pending = {}
    count = 0
    for n, row in enumerate(rows, 1):
        op, *args = row.split()
        if op in ('REGISTER', 'APPEND_TO_REGISTER'):
            continue
        if op in ('NEG', 'Z', 'CZ'):
            assert len(args) == {'NEG': 2, 'Z': 3, 'CZ': 4}[op]
            assert args[-2] == 'if'
            b = args[-1]
            assert b in pending
            value = m.MASK
            for t in args[:-2]:
                val = q[int(t[1:])]
                assert val <= m.MASK
                value &= val
            pending[b] ^= value
            continue
        assert 'if' not in args
        i = int(args[0][1:])
        if op == 'HMR':
            b = args[1]
            assert not pending.get(b, 0) and q[i] <= m.MASK, (n, b)
            pending[b], q[i] = q[i], 0
            count += 1
        elif op == 'X':
            q[i] ^= m.MASK
        elif op == 'CX':
            q[int(args[1][1:])] ^= q[i]
        elif op == 'CCX':
            j, k = [int(t[1:]) for t in args[1:]]
            assert max(q[i], q[j]) <= m.MASK, n
            q[k] ^= q[i] & q[j]
        else:
            raise ValueError(row)
    assert not any(pending.values()), 'uncorrected HMR phase'
    assert len(expected) == 35
    assert q == [v ^ (expected[i-11] if 11 <= i < 46 else 0) for i,v in enumerate(initial)]
    return count
