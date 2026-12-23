"""Use the mixed cache only where the low-address indicator is true."""
import json
from pathlib import Path
import sys

import kickmix as km

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'exp-f197')]
from certify import certify, m
from importlib import import_module
prev = import_module('experiments.exp-f197.build')
base = prev.base


def correct(lines, stack, state, wires, delta):
    assert len(stack) == 82
    low_forms = {1:0, 2:1, 4:2, 8:3, 3:17, 5:24, 6:31, 9:38, 10:45,
                 12:47, 7:48, 11:49, 13:50, 14:51, 15:52}
    for lo in range(16):
        high_rows = [prev.compress(x, lo) for x in delta]
        if not any(high_rows):
            continue
        assert lo >= 3
        low = sum(1 << idx for mask, idx in low_forms.items() if mask & lo == lo)
        basis = {}
        for i in [46, *range(4, 11), *range(53, 124)]:
            prev.insert(basis, prev.compress(state[i], lo), 1 << i)
        for high, output_indices in base.factor(high_rows):
            expr = prev.insert(basis, high)
            assert expr is not None
            fan, x, y = prev.controls(low, expr, wires)
            lines.extend(fan)
            prev.fanout(lines, sum(1 << (i-1) for i in output_indices), f'CCX q{x} q{y}')
            lines.extend(fan[::-1])


def main():
    sources = iter(enumerate(m.load()))
    proofs = []

    def build(values):
        k, rows = next(sources)
        if k == 0:
            c = km.Circuit('\n'.join(rows))
        elif sum(row.startswith('CCX ') for row in rows) < 220:
            c = prev.rebuild(rows, correction=correct, retain=82)
        else:
            c = prev.paired.build(values)
        expected = [sum((x >> j & 1) << i for i, x in enumerate(values)) for j in range(35)]
        hmr = certify(str(c).splitlines(), expected)
        proofs.append(dict(loader=k, hmr=hmr, addresses=m.N, symbolic_word_bits=35))
        return c

    base.verify_family(build, HERE / 'out/dfthcsos', HERE / 'checks.json')
    (HERE / 'proofs.json').write_text(json.dumps(proofs, indent=2)+'\n')


if __name__ == '__main__':
    main()
