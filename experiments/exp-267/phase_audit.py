"""Exact Boolean-polynomial audit of guarded InvSqrt route phases; no rewrite."""
from pathlib import Path
from itertools import combinations
import hashlib
import importlib.util
import json

FLAGS = (25, 26, 28, 29, 31, 32, 33)
GUARDS = ('b528', 'b526', 'b520')


def solve(rows, values, n):
    """Solve a binary equation system, returning one solution or None."""
    pivots = {}
    for a, b in zip(rows, values):
        while a:
            p = (a & -a).bit_length() - 1
            if p not in pivots:
                pivots[p] = (a, b)
                break
            x, y = pivots[p]
            a, b = a ^ x, b ^ y
        if not a and b:
            return None
    result = 0
    for p in sorted(pivots, reverse=True):
        a, b = pivots[p]
        if b ^ ((a & result).bit_count() % 2):
            result |= 1 << p
    assert all((a & result).bit_count() % 2 == b for a, b in zip(rows, values))
    return result


def monomials(degree):
    return [sum(1 << i for i in group) for d in range(degree + 1)
            for group in combinations(range(7), d)]


def fit(values, profiles, domain=False):
    coefficients = []
    for bit in range(23):
        chosen = [(j, p) for j, p in enumerate(profiles)
                  if not domain or bit == 22 or bit < min(22, 2 * j + 2)]
        for degree in range(8):
            terms = monomials(degree)
            rows = [sum(int(p & t == t) << k for k, t in enumerate(terms)) for _, p in chosen]
            rhs = [(values[p] >> bit) & 1 for _, p in chosen]
            solution = solve(rows, rhs, len(terms))
            if solution is not None:
                used = [t for k, t in enumerate(terms) if solution >> k & 1]
                actual = max((t.bit_count() for t in used), default=0)
                coefficients.append(dict(output_bit=bit if bit < 22 else 'constant',
                                         minimum_flag_degree=degree, monomials=used,
                                         phase_degree=actual + int(bit < 22 and bool(used))))
                break
    total = max(c['phase_degree'] for c in coefficients)
    return dict(free_Z_CZ_possible=total <= 2 and all(
                    c['minimum_flag_degree'] <= (1 if c['output_bit'] != 'constant' else 2)
                    for c in coefficients),
                minimum_total_phase_degree=total, coefficients=coefficients)


def legal_free_test(values, profiles):
    """Allow ALL output-data/flag Z and CZ terms, including a free constant.

    A contradiction on these actual legal x is an exact impossibility witness.
    This also covers data-data CZ gates, which coefficient fitting alone omits.
    """
    terms = [()] + [(i,) for i in range(29)] + list(combinations(range(29), 2))
    samples = []
    for j, profile in enumerate(profiles):
        low = [0] + [1 << k for k in range(2 * j)]
        low += [(1 << a) | (1 << b) for a, b in combinations(range(2 * j), 2)]
        for high in (1, 2, 3):
            for tail in low:
                x = (high << (2 * j)) | tail
                if x <= 3133452: samples.append((x, profile))
    pivots, encoded, targets = {}, [], []
    for index, (x, profile) in enumerate(samples):
        assignment = x | (profile << 22)
        a = sum(int(all(assignment >> bit & 1 for bit in term)) << k
                for k, term in enumerate(terms))
        b = ((values[profile] & x).bit_count() ^ (values[profile] >> 22)) & 1
        encoded.append(a); targets.append(b)
        witness = 1 << index
        while a:
            pivot = (a & -a).bit_length() - 1
            if pivot not in pivots:
                pivots[pivot] = (a, b, witness)
                break
            left, right, history = pivots[pivot]
            a, b, witness = a ^ left, b ^ right, witness ^ history
        if not a and b:
            selected = [i for i in range(index + 1) if witness >> i & 1]
            check_a = check_b = 0
            for i in selected: check_a ^= encoded[i]; check_b ^= targets[i]
            assert check_a == 0 and check_b == 1
            return dict(free_Z_CZ_possible=False, permitted_feature_count=len(terms),
                        constant_phase_allowed=True,
                        contradiction_legal_x=[samples[i][0] for i in selected],
                        certificate='Every constant/Z/CZ feature XORs to0 over witness; target phase XORs to1.')
    raise AssertionError('Free-gate fit not disproved; extend audit before claiming equivalence')


def audit():
    source = Path('tmp/exp258/invsqrt.kmx')
    provenance = json.loads(Path('tmp/exp265/route_audit.json').read_text())
    contracts = json.loads(Path('tmp/exp265/contracts_full.json').read_text())
    assert provenance['kmb_to_kmx_verified'] and contracts['full_legal_x_checked']
    assert hashlib.sha256(source.read_bytes()).hexdigest() == provenance['kmx_sha256']
    spec = importlib.util.spec_from_file_location('route_adapter', Path(__file__).parents[1] / 'exp-265/adapter.py')
    adapter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(adapter)
    lines = source.read_text().splitlines()
    start, end = provenance['region_zero_based_half_open']
    stop = contracts['boundary_observations_zero_based']['output_after_line'] + 1
    assert (start, stop, end) == (30887, 31363, 31438)
    gates = [adapter.parse(line) for line in lines[start:stop]]
    originals = [dict(line=i, instruction=lines[i]) for i in range(start, stop)
                 if lines[i].split()[0] in {'CZ', 'Z'}]
    assert len(originals) == 8
    tables = {guard: [] for guard in GUARDS}
    for profile in range(128):
        q = [1 << i if i < 22 else 0 for i in range(36)]
        for i, w in enumerate(FLAGS): q[w] = ((profile >> i) & 1) << 22
        phases = dict.fromkeys(GUARDS, 0)
        for i in range(len(gates) - 1, -1, -1):
            op, w = gates[i]
            if op == 'CZ':
                guard = lines[start + i].split(' if ')[1]
                assert guard in GUARDS and w[0] in FLAGS
                assert q[w[0]] in (0, 1 << 22)
                if q[w[0]]: phases[guard] ^= q[w[1]]
            elif op == 'CX': q[w[1]] ^= q[w[0]]
            elif op == 'SWAP': q[w[0]], q[w[1]] = q[w[1]], q[w[0]]
            elif op == 'CSWAP':
                assert q[w[0]] in (0, 1 << 22)
                if q[w[0]]: q[w[1]], q[w[2]] = q[w[2]], q[w[1]]
            else: raise AssertionError(op)
        for guard in GUARDS: tables[guard].append(phases[guard])
    results = {}
    for guard, values in tables.items():
        anf = values.copy()
        for bit in range(7):
            for mask in range(128):
                if mask >> bit & 1: anf[mask] ^= anf[mask ^ (1 << bit)]
        # Exact inverse transform: evaluate every reconstructed Boolean function.
        for p in range(128):
            value = 0
            for mask, outputs in enumerate(anf):
                if p & mask == mask: value ^= outputs
            assert value == values[p]
        results[guard] = dict(output_coefficient_truth_table=values,
                             exact_anf=[dict(flag_monomial_mask=m, output_coefficient_mask=v)
                                        for m, v in enumerate(anf) if v],
                             all_128_profiles=fit(values, list(range(128))),
                             legal_11_profiles_full_output=fit(values, contracts['class_flag_profiles']),
                             legal_11_profiles_actual_domains=fit(values, contracts['class_flag_profiles'], True),
                             actual_legal_inputs_all_free_Z_CZ=legal_free_test(values, contracts['class_flag_profiles']))
    report = dict(source_kmb_sha256=provenance['kmb_sha256'],
                  source_kmx_sha256=provenance['kmx_sha256'],
                  audited_region_zero_based_half_open=[start, stop],
                  untouched_suffix_zero_based_half_open=[stop, end],
                  flag_wire_order=list(FLAGS), original_phase_terms=originals,
                  class_profiles=contracts['class_flag_profiles'], guards=results,
                  exact=True, phase_arithmetic='Boolean GF(2); phase (-1)^polynomial',
                  claim='Only the eight interior CZ terms; each classical measurement guard kept separate.')
    return report


def main():
    report = audit()
    out = Path('tmp/exp267/phase_audit.json')
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + '\n')
    for guard, result in report['guards'].items():
        print(guard, {scope: (result[scope]['free_Z_CZ_possible'], result[scope]['minimum_total_phase_degree'])
                      for scope in ('all_128_profiles', 'legal_11_profiles_full_output', 'legal_11_profiles_actual_domains')})


if __name__ == '__main__': main()
