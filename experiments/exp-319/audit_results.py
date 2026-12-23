"""Strictly reaggregate saved numerical native tasks and record the rejection gate."""
import json
from pathlib import Path

from verify_candidate import RUNNER, SOURCE, VERIFIER, runner


def read(path):
    return json.loads(path.read_text())


def main():
    root = Path('tmp/exp319')
    job = root/'one_shot'
    settings = read(job/'settings.json')
    assert settings['circuit_sha256'] == settings['file_sha256'] == SOURCE
    assert settings['runner_sha256'] == RUNNER and settings['verifier_sha256'] == VERIFIER
    assert settings['batch_size'] == 2044
    assert settings['spec'] == dict(width=22, max_x=3133452, beta='1',
        precision_bits=24, shots_per_x=1, system_qubits=6540)
    assert runner.digest_bytes(Path(__file__).with_name('verify_candidate.py').read_bytes()) == settings['coordinator_sha256']
    manifest = read(job/'manifest.json')
    assert manifest['state'] == 'complete' and manifest['workers'] == 2
    assert manifest['task_count'] == manifest['validated_task_count'] == 24
    assert manifest['settings_sha256'] == runner.fingerprint(settings)
    payloads = [read(job/f'shard-{i}.json') for i in range(2)]
    module, circuit = runner.load_official(settings)

    def saved_results(fn, tasks, max_workers):
        assert runner.fingerprint(tasks) == manifest['task_sha256']
        return runner.merge_payloads(payloads, settings, tasks, 2)

    module._run_parallel = saved_results
    reaggregated = runner.verify(module, circuit, settings)
    native = read(job/'metrics.json')
    assert reaggregated == native
    assert native['status'] == 'PASS' and native['verified_shots'] == 3133452
    assert all((job/f'shard-{i}.log').stat().st_size == 0 for i in range(2))
    smoke = read(root/'smoke/comparison.json')
    assert smoke['status'] == 'PASS' and smoke['exact_entire_metrics_equal']
    assert smoke['verified_shots'] == 130816
    incumbent = read(Path('tmp/exp315/all_x_one_shot_batch2044/metrics.json'))
    assert incumbent['status'] == 'PASS' and incumbent['verified_shots'] == native['verified_shots']
    assert incumbent['circuit_sha256'] == '469dd662a7d2662da7f806f0dc5a5ad8ed24f79ff3118f3f921f7f257f6b513b'
    assert native['score'] >= incumbent['score']
    full = root/'full64'
    cancelled = read(full/'cancellation.json')
    assert cancelled['state'] == 'cancelled_unpromising_numerical_candidate'
    assert cancelled['all_owned_processes_confirmed_absent'] and not (full/'metrics.json').exists()
    partial = [dict(path=p.name, sha256=runner.digest_bytes(p.read_bytes()),
                    persisted_rows=len(read(p)['rows']))
               for p in sorted(full.glob('shard-*.checkpoint.json'))]
    record = dict(status='PASS', source_sha256=SOURCE,
        strict_original_verifier_reaggregation_exact=True, unique_native_tasks=24,
        whole_input_verified_shots=3133452, whole_input_cost=native['score'],
        incumbent_same_scope_cost=incumbent['score'],
        whole_input_cost_difference=native['score']-incumbent['score'],
        rotation_eps_equal=native['rotation_eps'] == incumbent['rotation_eps'],
        smoke_entire_metrics_equal=True, full64_complete=False,
        full64_disposition=cancelled['state'], partial_checkpoints=partial,
        candidate_adopted=False, new_submission=False,
        scope='Whole-input one-shot proof and explicit incomplete full64 disposition; no overall-score improvement claimed')
    runner.write_json(root/'audit.json', record)
    print(json.dumps(record), flush=True)


if __name__ == '__main__':
    main()
