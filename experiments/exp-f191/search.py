"""Search exact affine CCX toggles on both valid traversals of ANGLE_k."""
from importlib import import_module
import hashlib
import json
from pathlib import Path
import sys

import kickmix as km

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
reduce_product = import_module('experiments.exp-f190.search').reduce_product
N = 1219
MASK = (1 << N) - 1


def load():
    config = json.loads((HERE.parent / 'exp-f175/package.json').read_text())
    family = []
    for i in range(15):
        item = config['members'][f'dfthcsos/angle_k_{i}.kmb']
        path = ROOT / item['source']
        assert hashlib.sha256(path.read_bytes()).hexdigest() == item['expected_sha256']
        c = km.Circuit.from_file(path, format='kmb')
        reg = c.register_data
        assert [str(q) for name in ['selection'] + [f'word_{j}' for j in range(5)]
                for q in reg[name]] == [f'q{j}' for j in range(46)]
        assert c.num_qubits == 128
        family.append(str(c).splitlines())
    return family


def apply(rows, state, mask, inspect=None):
    q = state.copy()
    for line, row in enumerate(rows, 1):
        op, *args = row.split()
        if op in ('REGISTER', 'APPEND_TO_REGISTER', 'CZ', 'Z', 'NEG'):
            continue
        if 'if' in args:
            raise ValueError(row)
        a = [int(t[1:]) for t in args]
        if op == 'CCX':
            if inspect:
                inspect(line, a, q)
            q[a[2]] ^= q[a[0]] & q[a[1]]
        elif op == 'CX':
            q[a[1]] ^= q[a[0]]
        elif op == 'HMR':
            q[a[0]] = 0
        elif op == 'X':
            q[a[0]] ^= mask
        else:
            raise ValueError(row)
    assert q[:11] == state[:11] and not any(q[46:])
    return q


def paired_states(family):
    xs = [sum(((x >> j) & 1) << x for x in range(N)) for j in range(11)]
    states = [xs + [0]*117]
    for rows in family:
        states.append(apply(rows, states[-1], MASK))
    for i, rows in enumerate(family):
        assert apply(rows, states[i+1], MASK) == states[i]
        yield [x | (y << N) for x, y in zip(states[i], states[i+1], strict=True)]


def main():
    family = load()
    report = []
    full = (1 << (2*N)) - 1
    for i, state in enumerate(paired_states(family)):
        matches = {}
        count = 0

        def inspect(line, a, q):
            nonlocal count
            count += 1
            expr = reduce_product('CCX', a, q, full)
            if expr is not None:
                matches[line] = expr

        result = apply(family[i], state, full, inspect)
        assert all(x == ((y >> N) | ((y & MASK) << N)) for x, y in zip(result, state))
        report.append(dict(loader=i, ccx=count, replacements=matches))
        print(i, count, len(matches))
    assert sum(r['ccx'] for r in report) == 3220
    (HERE / 'results.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    main()
