"""Inspect only the numerical InvSqrt member of account submission 60321813."""
from collections import Counter
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import zipfile

import kickmix as km

ARCHIVE_SHA = 'a25129df0132db72577ddbba416e45feb334d6022e93fb86030b8b964d229179'
CIRCUIT_SHA = '469dd662a7d2662da7f806f0dc5a5ad8ed24f79ff3118f3f921f7f257f6b513b'
VERIFIER_SHA = 'ddef520dec6b68d1cf0a6f328ddd36d79eb84570b9192cf3f7acaf073f06733a'


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--one-shot-all-x', action='store_true')
    args = parser.parse_args()
    max_x, shots = (3133452, 1) if args.one_shot_all_x else (19600, 64)
    root = Path('tmp/exp315')
    archive = root/'download/60321813.raw'
    verifier = Path('tmp/competition_data_refresh/verifiers/invsqrt/verify_submission_invsqrt.py')
    assert sha(archive) == ARCHIVE_SHA
    assert sha(verifier) == VERIFIER_SHA
    with zipfile.ZipFile(archive) as z:
        matches = [i for i in z.infolist() if i.filename == 'invsqrt.kmb']
        assert len(matches) == 1 and matches[0].file_size < 10_000_000
        raw = z.read(matches[0])
    assert hashlib.sha256(raw).hexdigest() == CIRCUIT_SHA
    inputs = root/'inputs'
    inputs.mkdir(exist_ok=True)
    circuit_path = inputs/'invsqrt.kmb'
    if circuit_path.exists():
        assert circuit_path.read_bytes() == raw
    else:
        circuit_path.write_bytes(raw)
    circuit = km.Circuit.from_file(io.BytesIO(raw), format='kmb')
    text = io.BytesIO()
    circuit.to_file(text, format='kmx')
    tokens = Counter(line.split()[0] for line in text.getvalue().decode().splitlines()
                     if line.strip() and not line.lstrip().startswith('#'))
    output = root/('all_x_one_shot_batch2044' if args.one_shot_all_x else 'limited')
    output.mkdir(exist_ok=False)
    identity = dict(submission_ref='60321813', archive_sha256=ARCHIVE_SHA,
                    member='invsqrt.kmb', circuit_sha256=CIRCUIT_SHA,
                    verifier_sha256=VERIFIER_SHA, num_qubits=circuit.num_qubits,
                    static_toffoli=int(circuit.operation_statistics().num_toffoli_like),
                    operation_tokens=dict(tokens),
                    scope='Numerical inverse square root only; no other archive member opened.')
    (output/'identity.json').write_text(json.dumps(identity, indent=2)+'\n')
    command = [sys.executable, '-X', 'utf8', str(verifier), str(circuit_path),
               '--max-x', str(max_x), '--shots-per-x', str(shots), '--max-workers', '2',
               '--batch-size', '2044' if args.one_shot_all_x else '256']
    with (output/'metrics.json').open('w') as out, (output/'stderr.log').open('w') as err:
        result = subprocess.run(command, stdout=out, stderr=err, timeout=1800)
    (output/'process.json').write_text(json.dumps(dict(exit_code=result.returncode,
        command=command, max_x=max_x, shots_per_x=shots,
        full_input_domain_requested=args.one_shot_all_x,
        full_domain_64shot_checked=False), indent=2)+'\n')
    assert result.returncode == 0, 'Official verifier failed; inspect saved output'
    metrics = json.loads((output/'metrics.json').read_text())
    assert metrics['status'] == 'PASS' and metrics['verified_shots'] == max_x*shots
    assert metrics['circuit_sha256'] == CIRCUIT_SHA
    assert (output/'stderr.log').stat().st_size == 0
    print(json.dumps(metrics), flush=True)


if __name__ == '__main__':
    main()
