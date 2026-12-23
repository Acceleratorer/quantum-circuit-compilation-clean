import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import json
import kickmix as km
from optimize import HERE, prior, p, base, analyze, plan


def rebuild(rows):
    state, delta, outputs, products = analyze(rows)
    plan(state, delta, outputs, products)
    gates, _ = p.parse(rows)
    lines, stack = rows[:52], []
    wires = {i:i for i in range(11)}
    for idx, mask in zip(p.signs, [3, 5, 6, 9, 10]):
        x,y = base.set_bits(mask)
        wires[idx] = 46+len(stack)
        p.product(lines, stack, 1<<x, 1<<y, wires[idx], wires)
    for j, (_,a,b,_) in enumerate(gates[:77]):
        wires[j+47] = 46+len(stack)
        p.product(lines, stack, p.substitute(a), p.substitute(b), wires[j+47], wires)
    for j, val in enumerate(outputs):
        if val >> 46 & 1:
            lines.append(f'X q{11+j}')
        for x in p.linear(val & ((1 << 124)-1), wires):
            lines.append(f'CX q{x} q{11+j}')
    for a,b,v in products:
        fan,x,y = p.controls(a,b,wires)
        lines.extend(fan)
        p.fanout(lines, v, f'CCX q{x} q{y}')
        lines.extend(fan[::-1])
    prior.correct(lines,stack,state,wires,delta)
    while stack:
        lines.extend(stack.pop())
    return km.Circuit('\n'.join(lines))


def main():
    sources = iter(enumerate(prior.m.load()))
    proofs = []

    def build(values):
        k, rows = next(sources)
        if k == 0:
            c = km.Circuit('\n'.join(rows))
        elif sum(row.startswith('CCX ') for row in rows) < 220:
            c = rebuild(rows)
        else:
            c = p.paired.build(values)
        expected = [sum((x >> j & 1) << i for i, x in enumerate(values)) for j in range(35)]
        hmr = prior.certify(str(c).splitlines(), expected)
        proofs.append(dict(loader=k, hmr=hmr, addresses=prior.m.N, symbolic_word_bits=35))
        return c

    base.verify_family(build, HERE / 'out/dfthcsos', HERE / 'checks.json')
    (HERE / 'proofs.json').write_text(json.dumps(proofs, indent=2)+'\n')


if __name__ == '__main__':
    main()
