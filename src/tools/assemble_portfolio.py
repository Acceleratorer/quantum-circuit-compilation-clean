"""Select lower-cost work only after validating full official receipts."""
import json
from pathlib import Path
import subprocess
import sys

from src.tools.portfolio_receipt import project, archive_hashes

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'experiments/exp-f175'
CANDIDATES = {
    'v11': ('experiments/exp-f183/out/invsqrt.kmb',
            '3366a5da95bb4a8001f0c694056252d2ff05eb66c43d5482131431588d046b0a'),
    'invsqrt': ('tmp/b182/invsqrt/cleanroom_r24_slot1_r23_7_ch0x3cc3_q36.kmb',
                'bb1ada0be6aba3b8a9d0e46f0378a7fd3b7a08632ccd810533e140f3e5f9f61c'),
    'dqi': ('tmp/b182/dqi/dqi_m15.kmb',
            'a245d193675198e073675895a0bff2b2877d027625ad53ed8438a9f6113d5cb1'),
}


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def assemble(exp, fallback=False):
    here = ROOT / 'experiments' / exp
    output = here / 'out/fallback' if fallback else here
    output.mkdir(parents=True, exist_ok=True)
    prefix = output.relative_to(ROOT).as_posix()
    if exp == 'exp-f188':
        inverse = ('experiments/exp-f188/out/invsqrt.kmb', read(here / 'fit.json')['sha256'])
        origin = 'V11 via Kozykappa with exp-f188 refit based on Kalidenaiarys'
        prior = read(BASE.parent / 'exp-f183/results.json')
        if read(here / 'invsqrt.json')['score'] >= prior['costs']['invsqrt']:
            raise ValueError('Refit did not improve V11')
    else:
        inverse = CANDIDATES['v11' if exp == 'exp-f183' else 'invsqrt']
        origin = 'Wellkilo V11 via Kozykappa' if exp == 'exp-f183' else 'Maoxin123 R24'
    candidates = {'invsqrt': inverse}
    if not fallback:
        candidates['dqi'] = CANDIDATES['dqi']

    def save(name, data):
        (output / name).write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')

    config = read(BASE / 'package.json')
    receipt = read(BASE / 'receipt.json')
    baseline = read(BASE / 'results.json')
    changed = []
    for task, (path, digest) in candidates.items():
        report_path = here / 'invsqrt.json' if task == 'invsqrt' else BASE.parent / 'exp-f182/dqi.json'
        report = read(report_path)
        if report['score'] < baseline['costs'][task]:
            changed.append(task)
            config['members'][task+'.kmb'] = dict(source=path, expected_sha256=digest)
            receipt['reports'][task] = report_path.relative_to(ROOT).as_posix()
    if not changed:
        raise ValueError('No improvement')
    updates = [origin if k == 'invsqrt' else 'Maoxin123 M15' for k in changed]
    zip_name = 'submission.zip' if fallback else 'out/submission.zip'
    config.update(exp=exp, zip_path=f'{prefix}/{zip_name}',
                  manifest_path=f'{prefix}/manifest.json',
                  sources_note=', '.join(updates) + '. Remaining files from exp-f175. See source notices.')
    receipt['manifest'] = config['manifest_path']
    reports = {k: read(ROOT / v) for k, v in receipt['reports'].items()}
    hashes = {**baseline['hashes'], **{k: candidates[k][1] for k in changed}}
    project(reports, hashes, receipt['target'])
    save('package.json', config)
    save('receipt.json', receipt)
    subprocess.run([sys.executable, '-I', 'src/tools/package.py', str(output / 'package.json')],
                   check=True, cwd=ROOT)
    manifest = read(output / 'manifest.json')
    result = project(reports, archive_hashes(ROOT / config['zip_path'], manifest), receipt['target'])
    result.update(zip_sha256=manifest['zip_sha256'], changed=changed,
                  gain_vs_exp175=result['projected_gm']-baseline['projected_gm'], submitted=False)
    save('results.json', result)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('exp', choices=['exp-f182', 'exp-f183', 'exp-f188'])
    parser.add_argument('--fallback', action='store_true', help='Use the verified exp-f171 DQI')
    args = parser.parse_args()
    assemble(args.exp, args.fallback)
