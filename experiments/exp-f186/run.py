"""Compile and run the shared-product screen after exp-f184 export."""
import hashlib
import json
from pathlib import Path
import subprocess

import kickmix as km

HERE = Path(__file__).resolve().parent
OUT = HERE / 'out'
ROOT = HERE.parents[1]
OUT.mkdir(exist_ok=True)
binary = OUT / 'factor.exe'
subprocess.run(['g++', '-std=c++20', '-O3', HERE / 'factor.cpp', '-o', binary], check=True)
results = {}
for task, source, report, text in [
    ('v11', ROOT / 'experiments/exp-f183/out/invsqrt.kmb', 'exp-f183/invsqrt.json', OUT / 'v11.kmx'),
    ('m15', ROOT / 'tmp/b182/dqi/dqi_m15.kmb', 'exp-f182/dqi.json', HERE.parent / 'exp-f184/out/m15.kmx'),
]:
    receipt = json.loads((HERE.parent / report).read_text())
    with source.open('rb') as f:
        assert hashlib.file_digest(f, 'sha256').hexdigest() == receipt['circuit_sha256']
    if task == 'v11':
        km.Circuit.from_file(source, format='kmb').to_file(text)
    r = json.loads(subprocess.check_output([binary, text]))
    assert r['lines'] == receipt['num_ops'] + (23 if task == 'v11' else 54145)
    # The V11 static Toffoli count also includes controlled swaps.
    swaps = sum(line.startswith('CSWAP ') for line in text.read_text().splitlines()) if task == 'v11' else 0
    assert r['nonlinear'] + swaps == receipt['max_toffoli_count']
    r['circuit_sha256'] = receipt['circuit_sha256']
    pairs = r.pop('pairs')
    assert len(pairs) == r['pair_count']
    assert all(i[1] < j[0] for i, j in zip(pairs, pairs[1:]))
    (OUT / f'{task}.json').write_text(json.dumps(pairs))
    r['counts_by_kind'] = [sum(p[2] == k for p in pairs) for k in range(3)]
    r['examples'] = pairs[:3]
    results[task] = r
    print(task, r, flush=True)
(HERE / 'results.json').write_text(json.dumps(results, indent=2) + '\n')
