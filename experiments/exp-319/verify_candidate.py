"""Pinned native InvSqrt verification using the unchanged checkpoint runner."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'exp-307'))
import checkpoint_runner as runner

SOURCE = '620826329e008b34f7575aba8609e3729c090c55c1bcde369a64f92026bf0d7b'
VERIFIER = 'ddef520dec6b68d1cf0a6f328ddd36d79eb84570b9192cf3f7acaf073f06733a'
RUNNER = '137aa2fe3b1a342e4812dada26876164c80d76dc20eb6a15bb30dbeb46b837e2'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('smoke', 'one-shot', 'full64'))
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--resume-from', type=Path)
    parser.add_argument('--salt', default='')
    parser.add_argument('--workers', type=int, default=2)
    args = parser.parse_args()
    assert runner.digest_bytes(Path(runner.__file__).read_bytes()) == RUNNER
    settings = runner.settings_for('tmp/exp318_team_submission/invsqrt.kmb',
        'tmp/competition_data_refresh/verifiers/invsqrt/verify_submission_invsqrt.py',
        2044 if args.mode == 'smoke' else 3133452, args.salt, SOURCE)
    assert settings['verifier_sha256'] == VERIFIER
    # 2044 divides the legal input domain, and hence both one-shot and
    # 64-shot totals. Only the documented native batching flag changes.
    settings['batch_size'] = 2044
    settings['spec']['shots_per_x'] = 1 if args.mode == 'one-shot' else 64
    settings['coordinator_sha256'] = runner.digest_bytes(Path(__file__).read_bytes())
    settings['source_submission_ref'] = '60327337'
    if args.mode == 'smoke':
        assert args.resume_from is None
        args.output.mkdir(parents=True, exist_ok=False)
        module, circuit = runner.load_official(settings)
        native = runner.verify(module, circuit, settings)
        runner.write_json(args.output/'native.json', native)
        sharded = runner.parallel(settings, args.workers, args.output/'sharded')
        assert native == sharded, 'Entire native and sharded metric dictionaries differ'
        record = dict(status='PASS', exact_entire_metrics_equal=True,
                      verified_shots=native['verified_shots'], settings=settings)
        runner.write_json(args.output/'comparison.json', record)
        print(record, flush=True)
    else:
        metrics = runner.parallel(settings, args.workers, args.output, args.resume_from)
        print(metrics, flush=True)


if __name__ == '__main__':
    main()
