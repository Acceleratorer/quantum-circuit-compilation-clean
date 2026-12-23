"""Reject product dependencies using both required traversal states."""
from importlib import import_module
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
loader = import_module('experiments.exp-f191.search')


def insert(basis, value, key):
    mask = 1 << key
    while value:
        k = value.bit_length()
        if k not in basis:
            basis[k] = value, mask
            return None
        row, used = basis[k]
        value ^= row
        mask ^= used
    return mask ^ (1 << key)


def analyze(rows, paired):
    n = loader.N
    mask = loader.MASK
    address = [sum(((x >> j) & 1) << x for x in range(n)) for j in range(11)]
    inputs = address + [1 << (n+i) for i in range(35)] + [0]*82
    # Stop formal propagation at the first product involving a word variable.
    class WordControl(Exception):
        pass

    def check(line, a, q):
        if (q[a[0]] | q[a[1]]) > mask:
            raise WordControl(line)

    first_word_control = None
    try:
        loader.apply(rows, inputs, mask, check)
    except WordControl as stop:
        first_word_control = stop.args[0]
    inputs = paired
    mask = (1 << (2*n)) - 1
    basis = {}
    for j, val in enumerate([*inputs[:46], mask]):
        insert(basis, val, j)
    initial = len(basis)
    products, occupancy, matches = [], [], []

    def inspect(line, a, q):
        x, y, t = a
        assert (q[x] | q[y]) <= mask, (line, a)
        expr = insert(basis, q[x] & q[y], 47+len(products))
        if expr is not None:
            sources = [k for k in range(len(products)) if (expr >> (47+k)) & 1]
            matches.append(dict(line=line, target=t, sources=[products[k] for k in sources],
                                peak_before_ccx=max(occupancy[min(sources):]) if sources else None))
        products.append(line)
        occupancy.append(sum(bool(z) for z in q))

    end = loader.apply(rows, inputs, mask, inspect)
    assert all(x == ((y >> n) | ((y & loader.MASK) << n)) for x, y in zip(end, inputs))
    return dict(products=len(products), independent=len(basis)-initial, first_word_control=first_word_control, matches=matches)


if __name__ == '__main__':
    family = loader.load()
    results = [analyze(rows, paired) for rows, paired in zip(family, loader.paired_states(family))]
    print([(r['products'], r['independent']) for r in results])
    (HERE / 'results.json').write_text(json.dumps(results, indent=2)+'\n')
