"""Package the strict XOR build with unchanged exp-188 inverse and M15."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from src.tools.portfolio_receipt import archive_hashes, project


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def save(name, value):
    (HERE / name).write_text(json.dumps(value, indent=2)+'\n')


def main():
    base = HERE.parent / 'exp-188'
    chem = HERE.parent / 'exp-195'
    cfg = read(base / 'package.json')
    receipt = read(base / 'receipt.json')
    checks = read(chem / 'checks.json')
    if len(checks) != 15 or any(row['disagreements'] for row in checks):
        raise ValueError('failed alternate XOR probe')
    cfg.update(exp='exp-196', zip_path='experiments/exp-196/out/submission.zip',
               manifest_path='experiments/exp-196/manifest.json',
               sources_note='Exp-188 refit, Maoxin123 M15, exp-195 full XOR loaders from Maoxin123 words and Moran Zavdi factorization.')
    for k in range(15):
        key = f'dfthcsos/angle_k_{k}.kmb'
        path = chem / 'out' / key
        cfg['members'][key] = dict(source=path.relative_to(ROOT).as_posix(),
                                   expected_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    receipt['manifest'] = cfg['manifest_path']
    receipt['reports']['dfthcsos'] = 'experiments/exp-195/verifier.log'
    save('receipt.json', receipt)
    save('package.json', cfg)
    subprocess.run([sys.executable, '-I', 'src/tools/package.py', str(HERE / 'package.json')],
                   cwd=ROOT, check=True)
    manifest = read(HERE / 'manifest.json')
    hashes = archive_hashes(ROOT / cfg['zip_path'], manifest)
    result = project({k:read(ROOT / v) for k,v in receipt['reports'].items()}, hashes, receipt['target'])
    result.update(zip_sha256=manifest['zip_sha256'], submitted=False)
    save('results.json', result)
    print(result['projected_gm'])


if __name__ == '__main__':
    main()
