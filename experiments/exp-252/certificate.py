"""Certify a Chemistry column-rotation norm bound using exact sign counts."""
import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile

import numpy as np


def sign_certificate(x):
    x = np.asarray(x)
    assert x.ndim==3 and x.shape[-1]>0 and np.isfinite(x).all()
    assert x.shape[-1]<np.iinfo(np.int64).max//2
    groups = []
    for group,a in enumerate(x):
        positive = (a>0).astype(np.int64)
        negative = (a<0).astype(np.int64)
        same = positive@positive.T+negative@negative.T
        opposite = positive@negative.T+negative@positive.T
        conflicts = int(np.count_nonzero((same>0)&(opposite>0)))
        current = float(np.sum(np.sum(np.abs(a),axis=0)**2)/4)
        lower = float(np.sum(np.abs(a@a.T))/4)
        groups.append(dict(group=group,conflicting_ordered_pairs=conflicts,
                           nonzero_entries=int(np.count_nonzero(a)),current_h2=current,
                           gram_lower_h2=lower,attains_bound_exactly=conflicts==0))
    return dict(groups=groups,all_groups_attain_bound_exactly=all(g['attains_bound_exactly'] for g in groups),
                current_h2=sum(g['current_h2'] for g in groups),
                gram_lower_h2=sum(g['gram_lower_h2'] for g in groups))


def run(archive,output):
    with zipfile.ZipFile(archive) as z:
        payload = z.read('dfthcsos/submission.npz')
        p = dict(np.load(io.BytesIO(payload)))
    x = np.concatenate([p['W'],p['H2_I'][:,None,:]],axis=1)
    report = dict(source_npz_sha256=hashlib.sha256(payload).hexdigest(),
                  augmented_shape=list(x.shape),**sign_certificate(x))
    report['scope'] = 'Minimum H2 normalization at fixed augmented per-group row Gram matrices; not global Chemistry optimality'
    destination = Path(output)
    destination.parent.mkdir(parents=True,exist_ok=True)
    destination.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report),flush=True)
    return report


if __name__=='__main__': run(*sys.argv[1:])
