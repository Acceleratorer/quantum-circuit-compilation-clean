"""Select lower-cost work only after validating full official receipts."""
import json
from pathlib import Path
import subprocess
import sys

from src.tools.portfolio_receipt import project, archive_hashes

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = HERE.parent / 'exp-175'
NEW = {
    'invsqrt': ('tmp/b182/invsqrt/cleanroom_r24_slot1_r23_7_ch0x3cc3_q36.kmb',
                'bb1ada0be6aba3b8a9d0e46f0378a7fd3b7a08632ccd810533e140f3e5f9f61c'),
    'dqi': ('tmp/b182/dqi/dqi_m15.kmb',
            'a245d193675198e073675895a0bff2b2877d027625ad53ed8438a9f6113d5cb1'),
}


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def save(name, data):
    (HERE / name).write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')


def main():
    config = read(BASE / 'package.json')
    receipt = read(BASE / 'receipt.json')
    baseline = read(BASE / 'results.json')
    changed = []
    for task, (path, digest) in NEW.items():
        report = read(HERE / f'{task}.json')
        if report['score'] < baseline['costs'][task]:
            changed.append(task)
            config['members'][task+'.kmb'] = dict(source=path, expected_sha256=digest)
            receipt['reports'][task] = f'experiments/exp-182/{task}.json'
    if not changed:
        raise ValueError('No improvement')
    config.update(exp='exp-182', zip_path='experiments/exp-182/out/submission.zip',
                  manifest_path='experiments/exp-182/manifest.json',
                  sources_note='Maoxin123 public bundle for '+', '.join(changed)+
                  '. Remaining members from exp-175. See source notices in both READMEs.')
    receipt['manifest'] = config['manifest_path']
    reports = {k: read(ROOT / v) for k, v in receipt['reports'].items()}
    hashes = {**baseline['hashes'], **{k: NEW[k][1] for k in changed}}
    project(reports, hashes, receipt['target'])
    save('package.json', config)
    save('receipt.json', receipt)
    subprocess.run([sys.executable, '-I', 'src/tools/package.py', str(HERE / 'package.json')],
                   check=True, cwd=ROOT)
    manifest = read(HERE / 'manifest.json')
    result = project(reports, archive_hashes(ROOT / config['zip_path'], manifest), receipt['target'])
    result.update(zip_sha256=manifest['zip_sha256'], changed=changed,
                  gain_vs_exp175=result['projected_gm']-baseline['projected_gm'], submitted=False)
    save('results.json', result)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
