"""Refit 44-column weights on the actual rounded angle table."""
import io
from pathlib import Path
import sys
import zipfile
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-216'))
from fit import fit


if __name__=='__main__':
    archive,verifier_dir,rounded,destination = sys.argv[1:]
    with zipfile.ZipFile(archive) as z:
        p = dict(np.load(io.BytesIO(z.read('dfthcsos/submission.npz'))))
    data = np.load(rounded)
    p['angle_words'] = np.concatenate([p['angle_words'][:76],data['angle_words']])
    assert p['angle_words'].shape==(1219,75)
    p['W'] = data['W']
    p['H2_I'] = np.zeros((9,44))
    payload,source = io.BytesIO(),io.BytesIO()
    np.savez(payload,**p)
    with zipfile.ZipFile(source,'w') as z:
        z.writestr('dfthcsos/submission.npz',payload.getvalue())
    fit(source,verifier_dir,destination)
