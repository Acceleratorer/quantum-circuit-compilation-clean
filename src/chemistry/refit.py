import hashlib
import json
import shutil

import numpy as np

from src.chemistry.rotations import objective


def run(here, optimizer):
    config = json.loads((here.parent / 'exp-f175/package.json').read_text())
    sources = {}
    for name, member in config['members'].items():
        if not name.startswith('dfthcsos/'):
            continue
        path = here.parents[1] / member['source']
        if hashlib.sha256(path.read_bytes()).hexdigest() != member['expected_sha256']:
            raise ValueError(name)
        sources[path.name] = path
    with np.load(sources.pop('submission.npz'), allow_pickle=False) as z:
        arrays = dict(z)
    w = np.concatenate([arrays['W'], arrays['H2_I'][:, None, :]], axis=1)
    result, history = optimizer(w)
    gram = lambda x: x @ x.swapaxes(1, 2)
    residual = float(abs(gram(w) - gram(result)).max())
    if residual > 1e-11:
        raise ValueError('Gram drift')
    gain = objective(w) - objective(result)
    report = dict(initial=objective(w), gain=gain, max_gram_error=residual, sweeps=history)
    if gain > 1e-12:
        out = here / 'out/dfthcsos'
        out.mkdir(exist_ok=True, parents=True)
        for name, source in sources.items():
            shutil.copyfile(source, out / name)
        arrays.update(W=result[:, :-1, :], H2_I=result[:, -1, :])
        np.savez(out / 'submission.npz', **arrays)
        report['npz_sha256'] = hashlib.sha256((out / 'submission.npz').read_bytes()).hexdigest()
    return report
