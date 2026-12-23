from pathlib import Path
import sys
from importlib import import_module

import kickmix as km

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from residual import base, m, parse, signs, substitute, evaluate, compress

paired = import_module('experiments.exp-f195.build')


def linear(mask, wires):
    return [wires[i] for i in base.set_bits(mask & ~(1 << 46))]


def controls(a, b, wires):
    """Realize independent affine forms on two pivots, restoring by reversal."""
    x, y = linear(a, wires), linear(b, wires)
    if not set(x).difference(y):
        x, y, a, b = y, x, b, a
    u = next(i for i in x if i not in y)
    v = y[0]
    fan = [f'CX q{i} q{u}' for i in x if i != u]
    fan += [f'CX q{i} q{v}' for i in y if i != v]
    if a >> 46 & 1:
        fan.append(f'X q{u}')
    if b >> 46 & 1:
        fan.append(f'X q{v}')
    return fan, u, v


def product(lines, stack, a, b, t, wires):
    fan, x, y = controls(a, b, wires)
    lines.extend(fan + [f'CCX q{x} q{y} q{t}'] + fan[::-1])
    stack.append([f'HMR q{t} b0'] + fan + [f'CZ q{x} q{y} if b0'] + fan[::-1])


def fanout(lines, outputs, gate):
    target, *rest = [11+j for j in base.set_bits(outputs)]
    fan = [f'CX q{target} q{w}' for w in rest]
    lines.extend(fan + [f'{gate} q{target}'] + fan[::-1])


def insert(pivots, value, expr=0):
    while value:
        k = value.bit_length()
        if k not in pivots:
            pivots[k] = (value, expr)
            return None
        row, mask = pivots[k]
        value ^= row
        expr ^= mask
    return expr


def correct(lines, stack, state, wires, delta):
    # Span all 77 high-address functions. Only compute missing monomials.
    basis = {}
    for i in [46, *range(4, 11), *range(53, 97)]:
        high = compress(state[i], 0)
        assert all(state[i] >> j & 1 == high >> (j//16) & 1 for j in range(m.N))
        insert(basis, high, 1 << i)
    forms = {0: 1 << 46}
    for mask in range(1, 77):
        high = sum(1 << x for x in range(77) if x & mask == mask)
        idx = 130 + mask
        expr = insert(basis, high, 1 << idx)
        if expr is None:
            bit = mask & -mask
            t = 46 + len(stack)
            assert t < 128
            product(lines, stack, forms[bit], forms[mask ^ bit], t, wires)
            wires[idx] = t
            expr = 1 << idx
        else:
            expr ^= 1 << idx
        forms[mask] = expr
    low_forms = {1:0, 2:1, 4:2, 8:3, 3:17, 5:24, 6:31, 9:38, 10:45,
                 12:47, 7:48, 11:49, 13:50, 14:51, 15:52}
    for lo in range(16):
        low = sum(1 << idx for mask, idx in low_forms.items() if mask & lo == lo)
        if lo == 0:
            low |= 1 << 46
        high_rows = [compress(x, lo) for x in delta]
        for high, output_indices in base.factor(high_rows):
            expr = insert(basis, high)
            assert expr is not None
            fan, x, y = controls(low, expr, wires)
            lines.extend(fan)
            fanout(lines, sum(1 << (i-1) for i in output_indices), f'CCX q{x} q{y}')
            lines.extend(fan[::-1])


def rebuild(rows, correction=correct, retain=55):
    gates, out = parse(rows)
    assert all(t >= 46 for _,_,_,t in gates[:82])
    assert all(11 <= t < 46 for _,_,_,t in gates[82:])
    lines, stack = rows[:52], []
    wires = {i:i for i in range(11)}
    for idx, mask in zip(signs, [3, 5, 6, 9, 10]):
        x,y = base.set_bits(mask)
        wires[idx] = 46+len(stack)
        product(lines, stack, 1<<x, 1<<y, wires[idx], wires)
    for j, (_,a,b,_) in enumerate(gates[:77]):
        wires[j+47] = 46+len(stack)
        product(lines, stack, substitute(a), substitute(b), wires[j+47], wires)
    outputs = [substitute(o) for o in out]
    for j, val in enumerate(outputs):
        if val >> 46 & 1:
            lines.append(f'X q{11+j}')
        for x in linear(val & ((1 << 124)-1), wires):
            lines.append(f'CX q{x} q{11+j}')
    for j, (_,a,b,_) in enumerate(gates[82:], 82):
        keep = (1<<124)-1
        fan,x,y = controls(substitute(a) & keep, substitute(b) & keep, wires)
        lines.extend(fan)
        fanout(lines, sum(((v >> (47+j)) & 1) << i for i,v in enumerate(outputs)), f'CCX q{x} q{y}')
        lines.extend(fan[::-1])
    while len(stack) > retain:
        lines.extend(stack.pop())
    full, state = evaluate(gates, out, 82)
    partial, _ = evaluate(gates, out, 77)
    correction(lines, stack, state, wires, [x^y for x,y in zip(full, partial)])
    while stack:
        lines.extend(stack.pop())
    return km.Circuit('\n'.join(lines))


def main():
    sources = iter(m.load())
    def build(values):
        rows = next(sources)
        if sum(r.startswith('CCX ') for r in rows) < 220:
            return rebuild(rows)
        return paired.build(values)
    base.verify_family(build, HERE / 'out/dfthcsos', HERE / 'checks.json')


if __name__ == '__main__':
    main()
