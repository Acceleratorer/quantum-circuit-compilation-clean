"""Replace only pinned InvSqrt after source, upstream and local check gates."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'exp-249'))
from build import build, file_hash

BASE = '0bdc8e2e1eb3b9eeb2925c90d6ba7bbe0e656fcc967c1f70b1ec02b2eabe0c7e'
INV = '5091a7c4db40bbcc553773503e8f5bab0498a99d95124fd73b14287022051883'
SOURCE_ARCHIVE_SHA = '2a2738cc683f411994f4073b23e5a4eacf4a24fd2235626af06034fc9a821377'
SOURCE = 'https://www.kaggle.com/code/atakanaldemir/qcc-one-borrowed-qubit-17-adders'
LAST_RUN = '2026-12-21T23:45:52.123000'
UPSTREAM_HASHES = {
    'invsqrt-full.json': 'ee6fd38e90ac3dc0bb3631f9c79771132a706a1f66232db794b0a026ca490630',
    'invsqrt-alternate-full.json': '4bb10a7ee7226346a616228f11359b34bcff849ad41029b9e99467941eedbcd2',
    'INVERSE_LICENSE': 'cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30',
}
SCOPES = {'all_x_one_shot': 3133452, 'smoke_default': 1254400, 'smoke_alternate': 1254400}


def check_receipt(receipt, shots):
    assert receipt['status'] == 'PASS' and receipt['circuit_sha256'] == INV
    assert receipt['verified_shots'] == shots
    assert receipt['score'] < 59875.75300325285


def validate(root, upstream):
    assert file_hash(root / 'inputs/invsqrt.kmb') == INV
    source = json.loads((root / 'source.json').read_text())
    assert source['notebook'] == 'atakanaldemir/qcc-one-borrowed-qubit-17-adders'
    assert source['last_run_utc'] == LAST_RUN and source['notebook_version'] is None
    assert source['archive_sha256'] == SOURCE_ARCHIVE_SHA
    assert source['circuit_sha256'] == INV and source['selected_replacement'] == 'invsqrt.kmb'
    assert source['license'] == 'Apache-2.0'
    assert source['notebook_code_executed'] is False and source['notebook_log_inspected'] is False
    assert file_hash(upstream / 'submission.zip') == SOURCE_ARCHIVE_SHA
    for name, expected in UPSTREAM_HASHES.items():
        assert file_hash(upstream / name) == expected, 'Upstream evidence changed'
    assert source['license_file_sha256'] == UPSTREAM_HASHES['INVERSE_LICENSE']
    assert source['receipt_sha256'] == {name: value for name, value in UPSTREAM_HASHES.items() if name.endswith('.json')}
    for name in ('invsqrt-full.json', 'invsqrt-alternate-full.json'):
        check_receipt(json.loads((upstream / name).read_text()), 200540928)
    for name, shots in SCOPES.items():
        check_receipt(json.loads((root / f'{name}.json').read_text()), shots)
    comparison = json.loads((root / 'scheduler_comparison/comparison.json').read_text())
    assert len(comparison) == 2
    assert [row['salt'] for row in comparison] == ['', 'exp287-independent']
    for label, row in zip(('default', 'alternate'), comparison):
        assert row['exact_entire_metrics_equal'] is True
        check_receipt(row['metrics'], 1254400)
        directory = root / 'scheduler_comparison'
        sequential = json.loads((directory / f'{label}-sequential.json').read_text())
        parallel = json.loads((directory / f'{label}-parallel/metrics.json').read_text())
        manifest = json.loads((directory / f'{label}-parallel/manifest.json').read_text())
        assert row['metrics'] == sequential == parallel
        assert manifest['state'] == 'complete' and manifest['workers'] == 2
        assert manifest['validated_task_count'] == manifest['task_count']
    return source


def main():
    root = Path('tmp/exp287')
    upstream = Path('tmp/public_safe_refresh/atakan_borrowed_20261222')
    source = validate(root, upstream)
    receipts = root / 'upstream'
    receipts.mkdir(exist_ok=True)
    for dest, original in [('default', 'invsqrt-full.json'), ('alternate', 'invsqrt-alternate-full.json')]:
        target = receipts / f'{dest}.json'
        data = (upstream / original).read_bytes()
        if target.exists():
            assert target.read_bytes() == data, 'Preserve existing receipt'
        else:
            target.write_bytes(data)
    build('tmp/exp279/submission.zip', root / 'inputs/invsqrt.kmb', receipts,
          root / 'submission.zip', 'upstream', root / 'smoke_default.json',
          base_sha=BASE, inv_sha=INV, base_inv_cost=59875.75300325285, baseline_score=33.68119)
    path = root / 'archive_audit.json'
    report = json.loads(path.read_text())
    report.update(source=SOURCE, source_last_run_utc=LAST_RUN, source_archive_sha256=SOURCE_ARCHIVE_SHA,
                  license='Apache-2.0', independent_local_checks=SCOPES, all_x_shots_per_x=1,
                  limited_64shot_domain_max_x=19600, scheduler_entire_metrics_equal_both_salts=True,
                  independent_local_full64_completed_at_build=False, upstream_full_shots_each=200540928,
                  notebook_code_executed=False, retained_other_members=17)
    path.write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
