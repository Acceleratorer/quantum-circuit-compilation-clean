"""Adapter for exp-f175 chemistry inputs and the local competition verifier."""
import hashlib
import json
from pathlib import Path
import shutil
import sys

import numpy as np

from src.chemistry.one_body import OneBody

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'data/verifiers'))
from dfthcsos import verify
from dfthcsos.scoreinfra import dfthc_math as math


def model(data, arrays):
    vec = math.reconstruct_u_vectors(arrays['angle_words']/64, arrays['tree_edges'])
    vec /= np.linalg.norm(vec, axis=1, keepdims=True)
    one, two = math.split_u_vectors(vec, data.w)
    x = math.reconstruct_x(two, data.w)
    x = np.tril(x) + np.tril(x, -1).swapaxes(-1, -2)
    ref = data.ref
    h = ref['oei'] - 0.5*np.einsum('prrq->pq', ref['tei'])
    base = h - ref['electrons']*data.S/2 + data.beta_1*np.eye(len(one))
    offset = data.energy_upper - ref['ecore'] + ref['electrons']*data.beta_1
    return OneBody(base, x, one, data.w.sum(1), abs(data.w).sum(1), offset)


def inputs():
    source = ROOT / 'tmp/portfolio_verify/dfthcsos'
    config = json.loads((ROOT / 'experiments/exp-f175/package.json').read_text())
    for path in source.iterdir():
        member = config['members']['dfthcsos/' + path.name]
        if hashlib.sha256(path.read_bytes()).hexdigest() != member['expected_sha256']:
            raise ValueError(path)
    path = source / 'submission.npz'
    with np.load(path) as f:
        arrays = dict(f)
    data = verify.load_inputs(path)
    calc = model(data, arrays)
    return calc, arrays, source


def stage(here, arrays, source, best_h, report):
    if report['gain'] > 1e-10:
        out = here / 'out/dfthcsos'
        out.mkdir(exist_ok=True, parents=True)
        for loader in source.glob('*.kmb'):
            shutil.copyfile(loader, out / loader.name)
        arrays['H2_I'] = best_h.reshape(arrays['H2_I'].shape)
        np.savez(out / 'submission.npz', **arrays)
        report['sha256'] = hashlib.sha256((out / 'submission.npz').read_bytes()).hexdigest()
