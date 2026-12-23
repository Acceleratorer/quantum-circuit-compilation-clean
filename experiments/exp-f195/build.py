"""Pair two independent cross terms per Toffoli, correcting same-side products."""
from importlib import import_module
from pathlib import Path
import sys

import kickmix as km

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
base = import_module('experiments.exp-f194.build')


def decompose(coeff):
    # Group equal mixed columns. Output masks allow fanout into duplicated sign bits.
    columns = {}
    for j in range(35):
        high = tuple(sum(((val >> j) & 1) << (i+1)
                         for i, val in enumerate(coeff[low+16::16])) for low in range(1, 16))
        columns[high] = columns.get(high, 0) | (1 << j)
    for high, outputs in columns.items():
        terms = [(base.set_bits(h), lows) for h, lows in base.factor(high)]
        terms = [([16*i for i in h], lows) for h, lows in terms]
        for i in range(0, len(terms), 2):
            a,b = terms[i]
            c,d = terms[i+1] if i+1 < len(terms) else ([], [])
            yield outputs, a, b, c, d


def build(values):
    coeff = base.anf(values, 11)
    lines, wires, cleanup = base.cache(coeff)
    correction = {i: coeff[i] for i in [0, *wires]}
    for outputs, a, b, c, d in decompose(coeff):
        # (A+D)(B+C) = AB + CD + AC + BD. The last two products stay in cache.
        for left, right in [(a,c), (b,d)]:
            for u in left:
                for v in right:
                    if (u | v) < len(coeff):
                        correction[u | v] ^= outputs
        target, *others = [11+j for j in base.set_bits(outputs)]
        # Controls are disjoint by side at the two pivot positions only if
        # the high pivot of A avoids C and the low pivot of B avoids D.
        first = [wires[x] for x in a+d]
        second = [wires[x] for x in b+c]
        x = next(i for i in first if i not in second)
        y = next(i for i in second if i not in first)
        fan = [f'CX q{i} q{x}' for i in first if i != x]
        fan += [f'CX q{i} q{y}' for i in second if i != y]
        fan += [f'CX q{target} q{i}' for i in others]
        lines.extend(fan + [f'CCX q{x} q{y} q{target}'] + fan[::-1])
    for m, output in correction.items():
        for j in base.set_bits(output):
            lines.append(f'CX q{wires[m]} q{11+j}' if m else f'X q{11+j}')
    for a,b,t in reversed(cleanup):
        lines.extend([f'HMR q{t} b0', f'CZ q{a} q{b} if b0'])
    return km.Circuit('\n'.join(lines))


if __name__ == '__main__':
    base.verify_family(build, HERE / 'out/dfthcsos', HERE / 'checks.json')
