"""Restore missing pinned members through the Kaggle CLI. Never overwrite a file."""
import hashlib
import json
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATASET = 'manwithacat/vqcc-apache-public-picks'


def remote_name(name, digest):
    if name in ('invsqrt.kmb', 'dqi.kmb'):
        return f'circuits/{Path(name).stem}/{digest[:12]}.kmb'
    family = '7a7c8759f5ae' if name.endswith('.npz') else '8ab213a7a8ea'
    return f'circuits/chemistry/{family}/{Path(name).name}'


def check(path, digest):
    with path.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != digest:
            raise ValueError(f'Hash mismatch at {path}')


def restore(name, info):
    dest = ROOT / info['source']
    digest = info['expected_sha256']
    if dest.exists():
        check(dest, digest)
        return
    dest.parent.mkdir(exist_ok=True, parents=True)
    remote = remote_name(name, digest)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        subprocess.run(['kaggle', 'datasets', 'download', DATASET, '--file', remote,
                        '-p', tmp, '-q'], check=True)
        path = Path(tmp) / remote
        if not path.exists() and Path(str(path) + '.zip').exists():
            with zipfile.ZipFile(str(path) + '.zip') as z:
                entry, = z.namelist()
                with z.open(entry) as src, path.open('xb') as out:
                    shutil.copyfileobj(src, out)
        check(path, digest)
        dest.hardlink_to(path)


if __name__ == '__main__':
    members = json.loads(Path(__file__).with_name('package.json').read_text())['members']
    for name, info in members.items():
        restore(name, info)
        print('Verified', name)
