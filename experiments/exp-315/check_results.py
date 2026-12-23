"""Bind completed numerical InvSqrt receipts and reject sampled-only claims."""
import json
from pathlib import Path

from audit_invsqrt import CIRCUIT_SHA, VERIFIER_SHA, sha


def read(path):
    return json.loads(path.read_text())


def main():
    root = Path('tmp/exp315')
    assert sha(root/'inputs/invsqrt.kmb') == CIRCUIT_SHA
    limited = read(root/'limited/metrics.json')
    whole = read(root/'all_x_one_shot_batch2044/metrics.json')
    for folder, metrics, count in [('limited', limited, 1254400),
                                   ('all_x_one_shot_batch2044', whole, 3133452)]:
        assert metrics['status'] == 'PASS' and metrics['verified_shots'] == count
        assert metrics['circuit_sha256'] == CIRCUIT_SHA
        assert metrics['num_qubits'] == 36 and metrics['max_toffoli_count'] == 1559
        assert 0 <= metrics['worst_error_over_tolerance'] <= 1
        assert read(root/f'{folder}/process.json')['exit_code'] == 0
        identity = read(root/f'{folder}/identity.json')
        assert identity['circuit_sha256'] == CIRCUIT_SHA
        assert identity['verifier_sha256'] == VERIFIER_SHA
        assert (root/f'{folder}/stderr.log').stat().st_size == 0
    phase = read(root/'full_phase/summary.json')
    assert phase['source_sha256'] == CIRCUIT_SHA
    assert phase['verifier_sha256'] == VERIFIER_SHA
    assert phase['input_count'] == 3133452
    assert sha(root/'full_phase/features.npz') == phase['feature_sha256']
    assert sha(root/'full_phase/source.kmx') == phase['source_kmx_sha256']
    control, deletion = phase['trials']
    assert control['name'] == 'control' and control['status'] == 'full_feature_domain_checked'
    assert control['predicted_rotation_t_gain'] < .1
    assert deletion['name'] == 'drop_30' and deletion['status'] == 'lp_failed'
    assert deletion['iterations'][-1]['solver_status'] == 2
    assert all('candidate_file' not in row for row in phase['trials'])
    rewritten = read(root/'rewrites/summary.json')
    assert rewritten['source_sha256'] == CIRCUIT_SHA
    assert all(not row['improves_static_resource'] for row in rewritten['variants'])
    witness = read(root/'width_gate.json')
    assert witness['source_sha256'] == CIRCUIT_SHA and witness['augmented_rank'] == 37
    reference = read(Path('tmp/exp306/wellkilo_v11/smoke.json'))
    assert reference['status'] == 'PASS' and reference['verified_shots'] == limited['verified_shots']
    report = dict(status='PASS', limited_native_cost=limited['score'],
        whole_input_one_shot_cost=whole['score'],
        reference_v11_limited_cost=reference['score'],
        limited_component_cost_reduction_percent=100*(1-limited['score']/reference['score']),
        full_domain_64shot_checked=False, new_candidate=False, new_submission=False,
        scope='Existing account circuit independently screened; phase opportunities rejected. No new aggregate-score or leaderboard claim.')
    (root/'checked_results.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report))


if __name__ == '__main__':
    main()
