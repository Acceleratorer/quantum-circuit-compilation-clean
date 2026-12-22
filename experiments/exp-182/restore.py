"""Restore the two pinned public benchmark files. Never execute notebook code."""
from pathlib import Path
import hashlib
import lzma
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'tmp/b182'
DATA = 'maoxin123/vqcc-open-challenge-33794-bundle'
MEMBERS = {
    'invsqrt': ('invsqrt/cleanroom_r24_slot1_r23_7_ch0x3cc3_q36.kmb',
                'bb1ada0be6aba3b8a9d0e46f0378a7fd3b7a08632ccd810533e140f3e5f9f61c'),
    'dqi': ('dqi/dqi_m15.kmb.xz',
            '47e0b828bfa22d2bb11e277c1da6e46655624cd64366b843659c4727b8876bdb'),
}


def restore(task):
    remote, digest = MEMBERS[task]
    path = BASE / remote
    if not path.exists():
        subprocess.run(['kaggle', 'datasets', 'download', DATA, '--file', remote,
                        '-p', str(BASE), '-q'], check=True)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)
    if path.suffix == '.xz':
        target = path.with_suffix('')
        with lzma.open(path) as src:
            if target.exists():
                if hashlib.file_digest(src, 'sha256').digest() != file_hash(target):
                    raise ValueError(target)
            else:
                with target.open('xb') as dest:
                    shutil.copyfileobj(src, dest, 1 << 20)
        path = target
    print(path.relative_to(ROOT), file_hash(path).hex())


def file_hash(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').digest()


if __name__ == '__main__':
    for key in sys.argv[1:] or MEMBERS:
        restore(key)
