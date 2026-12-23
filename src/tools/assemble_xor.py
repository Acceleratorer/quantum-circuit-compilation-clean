"""Package the strict XOR build with unchanged exp-f188 inverse and M15."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.tools.portfolio_receipt import archive_hashes, project


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def assemble(exp, source, *, inverse=None, target=None):
    here = ROOT / 'experiments' / exp
    def save(name, value):
        (here / name).write_text(json.dumps(value, indent=2)+'\n')

    base = here.parent / 'exp-f188'
    chem = here.parent / source
    cfg = read(base / 'package.json')
    receipt = read(base / 'receipt.json')
    checks = read(chem / 'checks.json')
    if len(checks) != 15 or any(row['disagreements'] for row in checks):
        raise ValueError('failed alternate XOR probe')
    cfg.update(exp=exp, zip_path=f'experiments/{exp}/out/submission.zip',
               manifest_path=f'experiments/{exp}/manifest.json',
               sources_note=f'Exp-f188 refit, Maoxin123 M15, {source} full XOR loaders from Maoxin123 words and Moran Zavdi factorization.')
    if target is not None:
        receipt['target'] = target
    if inverse is not None:
        path, report, credit = inverse
        cfg['members']['invsqrt.kmb'] = dict(
            source=path.relative_to(ROOT).as_posix(),
            expected_sha256=read(report)['circuit_sha256'])
        receipt['reports']['invsqrt'] = report.relative_to(ROOT).as_posix()
        cfg['sources_note'] = cfg['sources_note'].replace('Exp-f188 refit', credit)
    for k in range(15):
        key = f'dfthcsos/angle_k_{k}.kmb'
        path = chem / 'out' / key
        cfg['members'][key] = dict(source=path.relative_to(ROOT).as_posix(),
                                   expected_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    receipt['manifest'] = cfg['manifest_path']
    receipt['reports']['dfthcsos'] = f'experiments/{source}/verifier.log'
    save('receipt.json', receipt)
    save('package.json', cfg)
    subprocess.run([sys.executable, '-I', 'src/tools/package.py', str(here / 'package.json')],
                   cwd=ROOT, check=True)
    manifest = read(here / 'manifest.json')
    hashes = archive_hashes(ROOT / cfg['zip_path'], manifest)
    result = project({k:read(ROOT / v) for k,v in receipt['reports'].items()}, hashes, receipt['target'])
    result.update(zip_sha256=manifest['zip_sha256'], submitted=False)
    submission = here / 'submission.json'
    if submission.exists():
        record = read(submission)
        if record.get('zip_sha256') == manifest['zip_sha256'] and record.get('submission_ref'):
            result.update(submitted=True, submission_ref=record['submission_ref'])
    save('results.json', result)
    print(result['projected_gm'])
