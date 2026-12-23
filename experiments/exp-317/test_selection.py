"""Exact numerical extraction ignores unrelated, deliberately invalid payloads."""
import hashlib
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import zipfile

import kickmix as km

from public_outputs import inspect_invsqrt, selected_name

assert selected_name('invsqrt.kmb') == 'invsqrt.kmb'
assert selected_name('export/invsqrt.kmb') == 'invsqrt.kmb'
assert selected_name('export\\submission.zip') == 'submission.zip'
assert selected_name('../invsqrt.kmb') == 'invsqrt.kmb'  # Only its fixed basename is staged.
for name in ('not_invsqrt.kmb', 'invsqrt.kmb.py', 'run.log', 'other.kmb', 'invsqrt.kmb/'):
    assert selected_name(name) is None

buffer = io.BytesIO()
km.Circuit('X q0\nX q0\n').to_file(buffer, format='kmb')
raw = buffer.getvalue()
with TemporaryDirectory() as directory:
    root = Path(directory)
    archive = root/'submission.zip'
    with zipfile.ZipFile(archive, 'w') as z:
        z.writestr('other.kmb', b'This is deliberately not a circuit.')
        z.writestr('invsqrt.kmb', raw)
    target = root/'invsqrt.kmb'
    result = inspect_invsqrt(archive, target)
    assert target.read_bytes() == raw
    assert result['invsqrt_sha256'] == hashlib.sha256(raw).hexdigest()
    assert result['qubits'] == 1 and result['static_toffoli'] == 0
    renamed = root/'submission.raw'
    archive.rename(renamed)
    assert inspect_invsqrt(renamed, root/'renamed_member.kmb')['invsqrt_sha256'] == result['invsqrt_sha256']
    with zipfile.ZipFile(root/'absent.zip', 'w') as z:
        z.writestr('other.kmb', b'Also not a circuit.')
    missing = root/'missing.kmb'
    assert inspect_invsqrt(root/'absent.zip', missing)['status'] == 'no_exact_invsqrt_member'
    assert not missing.exists()
print('PASS: numerical archive interoperability, unrelated invalid payload ignored, absent-member handling and basename selection')
