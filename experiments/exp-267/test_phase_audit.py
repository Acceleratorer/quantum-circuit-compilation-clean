"""Independent scalar replay of the exact commuting-phase coefficient tables."""
from pathlib import Path
import importlib.util
import random
from phase_audit import audit, GUARDS, FLAGS, solve


def main():
    rng = random.Random(267)
    for _ in range(100):
        n = rng.randrange(1, 7)
        rows = [rng.randrange(1 << n) for _ in range(8)]
        rhs = [rng.randrange(2) for _ in rows]
        exact = [x for x in range(1 << n)
                 if all((a & x).bit_count() % 2 == b for a, b in zip(rows, rhs))]
        result = solve(rows, rhs, n)
        assert (result is None) == (not exact)
        if result is not None: assert result in exact
    result = audit()
    spec = importlib.util.spec_from_file_location('adapter', Path(__file__).parents[1] / 'exp-265/adapter.py')
    adapter = importlib.util.module_from_spec(spec); spec.loader.exec_module(adapter)
    text = Path('tmp/exp258/invsqrt.kmx').read_text().splitlines()[30887:31363]
    gates = [adapter.parse(line) for line in text]
    cases = [(p, rng.randrange(1 << 22)) for p in range(128)]
    for guard in GUARDS:
        for x in result['guards'][guard]['actual_legal_inputs_all_free_Z_CZ']['contradiction_legal_x']:
            j = next(j for j in range(11) if x < 4 ** (j + 1))
            cases.append((result['class_profiles'][j], x))
    for profile, x in cases:
        inverse = adapter.replay(gates, profile, True)
        q = [((row & x).bit_count() ^ (row >> 22)) & 1 for row in inverse]
        phases = dict.fromkeys(GUARDS, 0)
        for line, (op, w) in zip(text, gates):
            if op == 'CX': q[w[1]] ^= q[w[0]]
            elif op == 'SWAP': q[w[0]], q[w[1]] = q[w[1]], q[w[0]]
            elif op == 'CSWAP':
                if q[w[0]]: q[w[1]], q[w[2]] = q[w[2]], q[w[1]]
            elif op == 'CZ': phases[line.split(' if ')[1]] ^= q[w[0]] & q[w[1]]
            else: raise AssertionError(op)
        assert sum(q[i] << i for i in range(22)) == x
        for guard in GUARDS:
            coefficients = result['guards'][guard]['output_coefficient_truth_table'][profile]
            expected = ((coefficients & x).bit_count() ^ (coefficients >> 22)) & 1
            assert phases[guard] == expected
    print('PASS: brute-force binary solver; exact scalar phase replay; legal-input contradiction witnesses')


if __name__ == '__main__': main()
