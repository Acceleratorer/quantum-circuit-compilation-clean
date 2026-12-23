"""Bounded pair-parity phase-feature search for numerical inverse square root."""
import argparse
from itertools import combinations
import json
from pathlib import Path
import sys
import time

import kickmix as km
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'exp-315'))
from audit_invsqrt import CIRCUIT_SHA, sha
sys.path.insert(0, str(HERE.parent/'exp-260'))
from fit_inputs import extra_phase
sys.path.insert(0, str(HERE.parent/'exp-257'))
from fit import UNIT, candidate_text, fit, rotation_cost


def parity_phase(text, first, second, coefficient):
    assert 0 <= first < second < 22
    tail = extra_phase('', second, coefficient)
    if not tail:
        return text
    toggle = f'CX q{first} q{second}\n'
    return text+toggle+tail+toggle


def checked_prefix(prior, feature_sha, pairs, margin):
    assert prior['status'] in ('budget_complete', 'complete')
    assert prior['source_sha256'] == CIRCUIT_SHA
    assert prior['feature_sha256'] == feature_sha
    assert prior['input_count'] == 3133452 and prior['pair_order_seed'] == 316
    assert prior['planned_pairs'] == len(pairs) and prior['baseline_margin_turns'] == margin
    expected = [(f'xor{a}_{b}_'+('control' if not drop else 'drop30'), [a, b], list(drop))
                for a, b in pairs for drop in ((), (30,))]
    rows = prior['trials']
    assert len(rows) <= len(expected)
    for row, (name, pair, dropped) in zip(rows, expected):
        assert (row['name'], row['parity_bits'], row['dropped_rotation_indices']) == (name, pair, dropped)
        assert 'candidate_file' not in row, 'Candidate-bearing prefixes need a separate artifact review'
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seconds', type=float, default=300)
    parser.add_argument('--output', type=Path, default=Path('tmp/exp316'))
    parser.add_argument('--continue-from', type=Path, help='Read an immutable candidate-free report prefix into a fresh output')
    args = parser.parse_args()
    assert args.seconds > 0
    root = args.output
    root.mkdir(exist_ok=False)
    feature_dir = Path('tmp/exp315/full_phase')
    metadata = json.loads((feature_dir/'summary.json').read_text())
    assert metadata['source_sha256'] == CIRCUIT_SHA
    assert sha(feature_dir/'features.npz') == metadata['feature_sha256']
    assert sha(feature_dir/'source.kmx') == metadata['source_kmx_sha256']
    with np.load(feature_dir/'features.npz', allow_pickle=False) as data:
        base = data['F']; error = data['base_error_turns']; tolerance = data['tolerance_turns']
        coefficients = data['coeff_turns']; lines = data['rotation_lines']
    assert base.shape == (3133452, 33) and len(error) == len(tolerance) == len(base)
    text = (feature_dir/'source.kmx').read_text()
    original = km.Circuit(text)
    stats = original.operation_statistics()
    old_t = int(stats.num_t_like)
    assert int(stats.num_z_pow(min_clifford_hierarchy_level=4)) == 33
    margin = float(np.min(tolerance-np.abs(error)))
    assert margin > 0
    augmented = np.empty((len(base), 34), dtype=np.uint8)
    augmented[:, :33] = base
    coeff = np.r_[coefficients, 0.]
    xs = np.arange(1, len(base)+1, dtype=np.uint64)
    pairs = list(combinations(range(22), 2))
    priority = list(combinations(range(6), 2))
    remainder = [pair for pair in pairs if pair not in priority]
    np.random.default_rng(316).shuffle(remainder)
    pairs = priority+remainder
    report = dict(status='running', source_sha256=CIRCUIT_SHA,
        feature_sha256=metadata['feature_sha256'], input_count=len(base),
        pair_order_seed=316, baseline_margin_turns=margin, budget_seconds=args.seconds,
        planned_pairs=len(pairs), trials=[],
        scope='Full legal-input fixed-HMR0 feature LP only; numerical feasibility is not a proof for every measurement history. Targeted controls and drop30 only; no exhaustive arithmetic claim.')
    previous_seconds = 0.
    if args.continue_from is not None:
        prior = json.loads(args.continue_from.read_text())
        report['trials'] = list(checked_prefix(prior, metadata['feature_sha256'], pairs, margin))
        previous_seconds = prior['elapsed_seconds']
        report.update(continued_from_report_sha256=sha(args.continue_from),
                      inherited_trials=len(report['trials']), budget_scope='new trials only')
    prefix_count = len(report['trials'])
    case_index = 0
    started = time.monotonic()

    def save():
        report['segment_elapsed_seconds'] = time.monotonic()-started
        report['elapsed_seconds'] = previous_seconds+report['segment_elapsed_seconds']
        temporary = root/'summary.json.tmp'
        temporary.write_text(json.dumps(report, indent=2)+'\n')
        temporary.replace(root/'summary.json')

    save()
    for first, second in pairs:
        augmented[:, 33] = (((xs >> first) ^ (xs >> second)) & 1).astype(np.uint8)
        for dropped in ((), (30,)):
            case_index += 1
            if case_index <= prefix_count:
                continue
            if time.monotonic()-started >= args.seconds:
                report['status'] = 'budget_complete'
                save()
                print(json.dumps(dict(status=report['status'], trials=len(report['trials']))), flush=True)
                return
            delta, row = fit(augmented, error, tolerance, coeff, dropped, bound=None)
            label = f'xor{first}_{second}_'+('control' if not dropped else 'drop30')
            row.update(name=label, parity_bits=[first, second], dropped_rotation_indices=list(dropped))
            if delta is not None:
                changed = candidate_text(text, lines, delta[:33], dropped)
                changed = parity_phase(changed, first, second, UNIT*delta[33])
                circuit = km.Circuit(changed)
                updated = circuit.operation_statistics()
                count = int(updated.num_z_pow(min_clifford_hierarchy_level=4))
                t_change = int(updated.num_t_like)-old_t
                gain = rotation_cost(33, margin)-rotation_cost(count, row['min_slack_turns'])-t_change
                assert circuit.num_qubits == original.num_qubits == 36
                assert int(updated.num_toffoli_like) == int(stats.num_toffoli_like) == 1559
                row.update(rotations=count, predicted_rotation_t_gain=gain,
                    static_t_count_change=t_change, added_phase_turns=float(UNIT*delta[33]))
                if gain > 1:
                    path = root/f'{label}.kmb'
                    circuit.to_file(path, format='kmb')
                    row.update(candidate_file=path.name, candidate_sha256=sha(path), native_verified=False)
            report['trials'].append(row)
            save()
            print(json.dumps({k:v for k,v in row.items() if k != 'iterations'}), flush=True)
    report['status'] = 'complete'
    save()


if __name__ == '__main__':
    main()
