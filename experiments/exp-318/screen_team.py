"""Native numerical screen of the completed team submission's changed InvSqrt."""
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'exp-315'))
from audit_invsqrt import CIRCUIT_SHA, VERIFIER_SHA, sha

SOURCE = '620826329e008b34f7575aba8609e3729c090c55c1bcde369a64f92026bf0d7b'


def main():
    root = Path('tmp/exp318_team_submission')
    source = root/'invsqrt.kmb'
    verifier = Path('tmp/competition_data_refresh/verifiers/invsqrt/verify_submission_invsqrt.py')
    assert sha(source) == SOURCE and sha(verifier) == VERIFIER_SHA
    output = root/'limited'
    output.mkdir(exist_ok=False)
    command = [sys.executable, '-X', 'utf8', str(verifier), str(source),
               '--max-x', '19600', '--shots-per-x', '64', '--max-workers', '2']
    with (output/'metrics.json').open('w') as out, (output/'stderr.log').open('w') as err:
        result = subprocess.run(command, stdout=out, stderr=err, timeout=600)
    (output/'process.json').write_text(json.dumps(dict(command=command,
        exit_code=result.returncode, source_sha256=SOURCE, verifier_sha256=VERIFIER_SHA), indent=2)+'\n')
    assert result.returncode == 0
    metrics = json.loads((output/'metrics.json').read_text())
    assert metrics['status'] == 'PASS' and metrics['verified_shots'] == 1254400
    assert metrics['circuit_sha256'] == SOURCE and (output/'stderr.log').stat().st_size == 0
    current = json.loads(Path('tmp/exp315/limited/metrics.json').read_text())
    assert current['status'] == 'PASS' and current['circuit_sha256'] == CIRCUIT_SHA
    report = dict(source_sha256=SOURCE, native_limited_cost=metrics['score'],
        current_limited_cost=current['score'], lower_limited_cost=metrics['score'] < current['score'],
        full_input_domain_checked_here=False, new_submission=False,
        scope='Only numerical member of existing team submission; no inference about other components')
    (output/'comparison.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report), flush=True)


if __name__ == '__main__':
    main()
