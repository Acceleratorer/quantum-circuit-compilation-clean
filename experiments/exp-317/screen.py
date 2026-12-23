"""Native limited screen of genuinely new numerical InvSqrt output hashes."""
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'exp-315'))
from audit_invsqrt import CIRCUIT_SHA, VERIFIER_SHA, sha

NEW_SHA = 'b91bdc131e814a9c8d1f5929be6a08f30106948d8621dc87ecf8a94842f3b757'


def main():
    root = Path('tmp/exp317_refresh')
    inventory = json.loads((root/'inventory.json').read_text())
    verifier = Path('tmp/competition_data_refresh/verifiers/invsqrt/verify_submission_invsqrt.py')
    assert sha(verifier) == VERIFIER_SHA
    reference = json.loads(Path('tmp/exp315/limited/metrics.json').read_text())
    assert reference['status'] == 'PASS' and reference['verified_shots'] == 1254400
    assert reference['circuit_sha256'] == CIRCUIT_SHA
    report = dict(scope='Limited native checks only; duplicates reuse identified existing evidence. No aggregate-score or full64shot proof.',
        reference_circuit_sha256=CIRCUIT_SHA, reference_limited_cost=reference['score'],
        verifier_sha256=VERIFIER_SHA, artifacts=[], new_native_checks=0)
    checked = {}
    checks = root/'checks'
    checks.mkdir(exist_ok=False)
    for source in inventory['sources']:
        assert source['worker_status'] == 'KernelWorkerStatus.COMPLETE' and source['all_pages_read']
        for index, artifact in enumerate(source['artifacts']):
            assert artifact['status'] == 'numerical_member_inspected'
            circuit = root/source['label']/f'{index:03}_invsqrt.kmb'
            digest = sha(circuit)
            assert digest == artifact['invsqrt_sha256']
            row = dict(notebook=source['notebook'], source_label=source['label'],
                       output_name=artifact['output_name'], invsqrt_sha256=digest)
            if digest == CIRCUIT_SHA:
                row.update(duplicate_of_current=True, native_check_repeated=False,
                           reused_evidence='exp315/limited and exp315/all_x_one_shot_batch2044')
            elif digest in checked:
                row.update(duplicate_of_source=checked[digest], native_check_repeated=False)
            else:
                assert digest == NEW_SHA, 'Unreviewed numerical payload identity'
                folder = checks/digest[:12]
                folder.mkdir()
                command = [sys.executable, '-X', 'utf8', str(verifier), str(circuit),
                           '--max-x', '19600', '--shots-per-x', '64', '--max-workers', '2']
                with (folder/'metrics.json').open('w') as out, (folder/'stderr.log').open('w') as err:
                    result = subprocess.run(command, stdout=out, stderr=err, timeout=600)
                (folder/'process.json').write_text(json.dumps(dict(command=command,
                    exit_code=result.returncode), indent=2)+'\n')
                assert result.returncode == 0
                metrics = json.loads((folder/'metrics.json').read_text())
                assert metrics['status'] == 'PASS' and metrics['verified_shots'] == 1254400
                assert metrics['circuit_sha256'] == digest
                assert (folder/'stderr.log').stat().st_size == 0
                row.update(native_check_repeated=True, verified_shots=metrics['verified_shots'],
                    limited_native_cost=metrics['score'],
                    lower_limited_cost_than_current=metrics['score'] < reference['score'],
                    full_domain_checked_here=False)
                report['new_native_checks'] += 1
                checked[digest] = source['label']
            report['artifacts'].append(row)
            (root/'screen.json').write_text(json.dumps(report, indent=2)+'\n')
            print(json.dumps(row), flush=True)


if __name__ == '__main__':
    main()
