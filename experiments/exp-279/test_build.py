"""Synthetic archive interoperability; receipts here are fixtures, not verifier evidence."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'exp-249'))
from build import build, file_hash


def main():
    with tempfile.TemporaryDirectory(prefix='exp279-') as name:
        root = Path(name)
        base = root / 'base.zip'
        candidate = root / 'candidate.bin'
        candidate.write_bytes(b'synthetic replacement')
        inv_sha = file_hash(candidate)
        with zipfile.ZipFile(base, 'w') as z:
            z.writestr('invsqrt.kmb', b'synthetic incumbent')
            for i in range(17):
                z.writestr(f'unchanged_{i}.bin', bytes([i]) * (100 + i))
        for label in ('default', 'alternate', 'smoke'):
            data = dict(status='PASS', circuit_sha256=inv_sha, score=80., verified_shots=200540928)
            (root / f'{label}.json').write_text(json.dumps(data))
        with contextlib.redirect_stdout(io.StringIO()):
            build(base, candidate, root, root / 'updated.zip', 'upstream', root / 'smoke.json',
                  base_sha=file_hash(base), inv_sha=inv_sha, base_inv_cost=100., baseline_score=10.)
        with zipfile.ZipFile(base) as a, zipfile.ZipFile(root / 'updated.zip') as b:
            assert a.namelist() == b.namelist()
            assert b.read('invsqrt.kmb') == candidate.read_bytes()
            assert all(a.read(f'unchanged_{i}.bin') == b.read(f'unchanged_{i}.bin') for i in range(17))
        audit = json.loads((root / 'archive_audit.json').read_text())
        assert audit['changed_members'] == ['invsqrt.kmb'] and audit['unchanged_member_count'] == 17
        assert abs(audit['projected_score'] - 10 * (100 / 80) ** (1 / 3)) < 1e-12
        try:
            build(base, candidate, root, root / 'bad.zip', base_sha='wrong')
        except AssertionError:
            pass
        else:
            raise AssertionError('Wrong base hash accepted')
    print('PASS: synthetic18-member streaming replacement,17 unchanged members, pricing and hash rejection')


if __name__ == '__main__':
    main()
