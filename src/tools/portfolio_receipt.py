"""Bind the three full verifier receipts to an 18-member portfolio archive."""
import hashlib
import io
import json
import math
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REFERENCE = dict(invsqrt=2076774.233715282, dqi=24439463583672.93, dfthcsos=3355599588.3155375)
SHOTS = dict(invsqrt=3133452 * 64, dqi=102400, dfthcsos=78016)
ARRAYS = ('U', 'W', 'H2_I', 'H1_I', 'Hsym_lower', 'tree_edges')


def archive_hashes(path, manifest):
    with open(path, 'rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != manifest['zip_sha256']:
            raise ValueError('archive hash mismatch')
    names = ['invsqrt.kmb', 'dqi.kmb'] + [
        f'dfthcsos/angle_k_{i}.kmb' for i in range(15)] + ['dfthcsos/submission.npz']
    chemistry = hashlib.sha256()
    hashes = {}
    with zipfile.ZipFile(path) as archive:
        if archive.namelist() != names or not manifest['all_checks_pass']:
            raise ValueError('invalid package layout or failed checks')
        for name, member in zip(names, manifest['members'], strict=True):
            with archive.open(name) as stream:
                h = hashlib.file_digest(stream, 'sha256').hexdigest()
            if name != member['name'] or h != member['sha256'] or h != member['expected_sha256']:
                raise ValueError(f'unpinned member {name}')
            if name.startswith('dfthcsos/angle'):
                chemistry.update(archive.read(name))
            elif name.endswith('.npz'):
                with zipfile.ZipFile(io.BytesIO(archive.read(name))) as npz:
                    for key in ARRAYS:
                        chemistry.update(npz.read(key + '.npy'))
            else:
                hashes[name[:-4]] = h
    hashes['dfthcsos'] = chemistry.hexdigest()
    return hashes


def project(reports, hashes, target):
    costs = {}
    for task, shots in SHOTS.items():
        r = reports[task]
        if r['status'] != 'PASS' or r['verified_shots'] != shots:
            raise ValueError(f'incomplete {task} verification')
        field = 'submission_sha256' if task == 'dfthcsos' else 'circuit_sha256'
        if task == 'dqi' and field not in r:
            field = 'sha256'  # Exp-f171 compact receipt
        if r[field] != hashes[task]:
            raise ValueError(f'{task} receipt mismatch')
        if task == 'dqi' and (r['value_errors'] or r['phase_errors']):
            raise ValueError('DQI errors')
        costs[task] = r['score']
        if not math.isfinite(costs[task]) or costs[task] <= 0:
            raise ValueError('invalid cost')
    gm = math.prod(REFERENCE[k] / costs[k] for k in costs) ** (1/3)
    ratio = (gm / target) ** 3
    return dict(costs=costs, hashes=hashes, verified_shots=SHOTS, projected_gm=gm,
                public_snapshot=target, required_product_drop=1-ratio,
                single_task_tie_costs={k: v * ratio for k, v in costs.items()})


def read(path):
    return (ROOT / path).read_text(encoding='utf-8-sig')


if __name__ == '__main__':
    config = json.loads(read(sys.argv[1]))
    manifest = json.loads(read(config['manifest']))
    reports = {k: json.loads(read(v)) for k, v in config['reports'].items()}
    result = project(reports, archive_hashes(ROOT / manifest['zip_path'], manifest), config['target'])
    result['zip_sha256'] = manifest['zip_sha256']
    print(json.dumps(result, indent=2))
