"""Integrate only the pinned public InvSqrt update after independent checks."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'exp-249'))
from build import build

BASE = '3b549f25fb1db100a34cba692a9bfccd67e9313a0950bc33e27ef9fde35d4a87'
INV = '2dc42c7a14a29cb806efc456e1f0eee5ce9c2dc44d1471572c69fbb2ca1781a2'


def main():
    root = Path('tmp/exp279')
    scopes = {'all_x_one_shot': 3133452, 'smoke_default': 1254400, 'smoke_alternate': 1254400}
    for name, shots in scopes.items():
        receipt = json.loads((root / f'{name}.json').read_text())
        assert receipt['status'] == 'PASS' and receipt['circuit_sha256'] == INV
        assert receipt['verified_shots'] == shots
    build('tmp/exp258/submission.zip', root / 'inputs/invsqrt.kmb', root / 'upstream',
          root / 'submission.zip', 'upstream', root / 'smoke_default.json',
          base_sha=BASE, inv_sha=INV, base_inv_cost=59893.773200875556, baseline_score=33.67782)
    path = root / 'archive_audit.json'
    report = json.loads(path.read_text())
    report.update(source='https://www.kaggle.com/code/atakanaldemir/qcc-one-borrowed-qubit-17-adders',
                  source_last_run_utc='2026-12-21T13:59:47.337000', license='Apache-2.0',
                  independent_local_checks=scopes, all_x_shots_per_x=1,
                  limited_64shot_domain_max_x=19600,
                  independent_local_full64_completed_at_build=False,
                  upstream_full_shots_each=200540928,
                  notebook_code_executed=False,
                  chemistry='Retained exp258 family, unchanged and locally full-verified')
    path.write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
