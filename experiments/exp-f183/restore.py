"""Extract the pinned V11 binary without executing any notebook cells."""
import base64
import hashlib
import json
import lzma
from pathlib import Path
import re
import subprocess

SLUG = 'kozykappa/vqcc-33-82499-compact-quantum-circuits'
SHA = '3366a5da95bb4a8001f0c694056252d2ff05eb66c43d5482131431588d046b0a'
HERE = Path(__file__).resolve().parent


def extract(notebook):
    for cell in notebook['cells']:
        if cell['cell_type'] != 'code':
            continue
        for encoded in re.findall(r"b64decode\('([A-Za-z0-9+/=]{10000,})'\)", ''.join(cell['source'])):
            raw = base64.b64decode(encoded, validate=True)
            if not raw.startswith(b'\xfd7zXZ'):
                continue
            decoded = lzma.LZMADecompressor(memlimit=64 << 20).decompress(raw, max_length=1 << 20)
            if hashlib.sha256(decoded).hexdigest() == SHA:
                return decoded
    raise ValueError('No pinned V11 payload')


if __name__ == '__main__':
    folder = HERE.parents[1] / 'tmp/m183/kozy'
    path = folder / (SLUG.split('/')[-1] + '.ipynb')
    if not path.exists():
        subprocess.run(['kaggle', 'kernels', 'pull', SLUG, '-p', str(folder)], check=True)
    circuit = extract(json.loads(path.read_text(encoding='utf-8')))
    out = HERE / 'out'
    out.mkdir(exist_ok=True)
    (out / 'invsqrt.kmb').write_bytes(circuit)
    print(SHA, len(circuit))
