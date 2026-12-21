"""Bounded partial-domain InvSqrt routing search using the current-source audit."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import sys
import time

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'exp-222'))
import search as solver


def load_contracts(path):
    raw = path.read_bytes()
    record = json.loads(raw)
    assert record['full_legal_x_checked'] and len(record['runs']) == 3
    assert record['source_kmb_sha256'] == '41ac27107e5494356d00fc8f5533ee6ef4729b0d3546183e10b5016c8806f18b'
    for row in record['runs']:
        assert row['inputs'] == 3133452
        assert all(row[k] for k in ('class_profiles_constant', 'selected_output_equals_x',
                                   'selected_input_equals_inverse_route_x', 'scratch_boundaries_zero'))
    profiles = record['class_flag_profiles']
    cuts = sorted({sum(((p & mask).bit_count() % 2) << j for j, p in enumerate(profiles))
                   for mask in range(128)} - {0})
    assert profiles[-1] == 0 and len(cuts) == 127
    assert cuts == [row['cut'] for row in record['achievable_parity_cuts']]
    solver.cp = np.asarray(cuts)
    solver.matrix = np.array([((solver.cp >> i) ^ (solver.cp >> j)) & 1 for i, j in solver.pairs])
    vectors = [tuple(row['inverse_lane_columns']) for row in record['partial_domain_lane_maps']]
    assert [len(v) for v in vectors] == list(range(1, 11)) + [10]
    assert all(solver.rank(v) == len(v) for v in vectors)
    return vectors, hashlib.sha256(raw).hexdigest()


def run(contracts, output, trials, limit, seconds):
    assert trials > 0 and limit > 0 and seconds > 0
    output.mkdir(parents=True, exist_ok=False)
    vectors, digest = load_contracts(contracts)
    a, b = solver.strengthen(vectors)
    started = time.monotonic()
    deadline = started + seconds
    rng = random.Random(266)
    report = dict(source_contracts_sha256=digest, source_contracts=str(contracts),
                  target_switches_per_lane=13, baseline_switches_per_lane=14,
                  constraints=len(b), trial_limit=trials, nodes_per_trial=limit,
                  seconds_limit=seconds, trials=[], best=[], solution=False,
                  scope='Necessary partial-domain routing search; not a phase-verified circuit or submission')

    def checkpoint():
        report['elapsed_seconds'] = time.monotonic() - started
        (output / 'summary.json').write_text(json.dumps(report, indent=2) + '\n')

    bound = solver.milp(np.ones(len(solver.cp)), integrality=1,
                        constraints=solver.LinearConstraint(a, b, np.inf),
                        options={'time_limit': min(seconds, 30.)})
    report['integer_bound_status'] = int(bound.status)
    report['integer_bound'] = float(bound.fun) if bound.fun is not None else None
    report['integer_dual_bound'] = float(bound.mip_dual_bound) if bound.mip_dual_bound is not None else None
    checkpoint()
    for trial in range(trials):
        if time.monotonic() >= deadline:
            break
        fit = solver.milp(np.array([rng.random() for _ in solver.cp]), integrality=1,
                          constraints=[solver.LinearConstraint(a, b, np.inf),
                                       solver.LinearConstraint(np.ones(len(solver.cp)), 13, 13)],
                          options={'time_limit': min(30., max(.001, deadline - time.monotonic()))})
        if fit.x is None:
            report['trials'].append(dict(trial=trial, milp_status=int(fit.status), nodes=0))
            checkpoint()
            if fit.status == 2:
                break
            continue
        profile = np.rint(fit.x).astype(int)
        assert profile.sum() == 13 and np.all(a @ profile >= b - 1e-7)
        nodes = 0
        deepest = []

        def search(v, remaining, path):
            nonlocal nodes, deepest
            nodes += 1
            if len(path) > len(deepest):
                deepest = path
            if len(path) == 13:
                assert not solver.distances(v).any()
                return True
            if nodes >= limit or time.monotonic() >= deadline:
                return False
            for c, u, w in solver.moves(v, remaining, rng):
                if nodes >= limit or time.monotonic() >= deadline:
                    break
                next_remaining = remaining.copy()
                next_remaining[c] -= 1
                assert next_remaining[c] >= 0
                if search(solver.step(v, c, u, w), next_remaining,
                          path + [(int(solver.cp[c]), u, w)]):
                    return True
            return False

        done = search(vectors, profile, [])
        report['trials'].append(dict(trial=trial, nodes=nodes, deepest=len(deepest),
                                    solution=done, milp_status=int(fit.status)))
        if len(deepest) > len(report['best']):
            report['best'] = deepest
            report['best_profile'] = [int(x) for x in np.repeat(solver.cp, profile)]
        report['solution'] = done
        checkpoint()
        print(json.dumps(report['trials'][-1]), flush=True)
        if done:
            break
    report['status'] = 'solution_requires_synthesis_and_phase_checks' if report['solution'] else 'no_solution_in_budget'
    checkpoint()


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('contracts', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--trials', type=int, default=64)
    p.add_argument('--nodes', type=int, default=10000)
    p.add_argument('--seconds', type=float, default=300.)
    args = p.parse_args()
    run(args.contracts, args.output, args.trials, args.nodes, args.seconds)
