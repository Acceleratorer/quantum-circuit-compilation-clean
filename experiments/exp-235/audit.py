"""Compare a public coefficient refit with exp-208 and evaluate changed words."""
from pathlib import Path
import hashlib
import io
import json
import sys
import zipfile
import numpy as np


def inspect(base,other,verifier_dir):
    sys.path.insert(0,verifier_dir)
    import verify
    changed = []
    with zipfile.ZipFile(base) as a,zipfile.ZipFile(other) as b:
        names = a.namelist()
        assert len(names)==len(set(names))==18
        assert set(b.namelist())==set(names) and len(b.namelist())==18
        for name in names:
            with a.open(name) as x,b.open(name) as y:
                old,new = hashlib.file_digest(x,'sha256').hexdigest(),hashlib.file_digest(y,'sha256').hexdigest()
            if old!=new:
                changed.append(dict(name=name,before=old,after=new))
        assert [x['name'] for x in changed]==['dfthcsos/submission.npz']
        old = dict(np.load(io.BytesIO(a.read('dfthcsos/submission.npz'))))
        new = dict(np.load(io.BytesIO(b.read('dfthcsos/submission.npz'))))
    assert old.keys()==new.keys()
    assert all(np.array_equal(old[k],new[k]) for k in ('angle_words','tree_edges'))
    arrays = [k for k in old if not np.array_equal(old[k],new[k])]
    inputs = verify.load_inputs(new)
    metrics = verify.evaluate_words(inputs,new['angle_words'],new['tree_edges'],7)
    assert verify.passes_accuracy(metrics)
    cost = metrics['lambda_eff']*12862*405
    with open(other,'rb') as f:
        archive_sha256 = hashlib.file_digest(f,'sha256').hexdigest()
    return dict(archive_sha256=archive_sha256,member_count=18,crc_checked_by_streaming=True,
                changed=changed,changed_arrays=arrays,metrics=metrics,cost=cost,
                baseline_cost=244110051.09578738,improves=cost<244110051.09578738,
                projected_score=33.64876*(244110051.09578738/cost)**(1/3))


if __name__=='__main__':
    print(json.dumps(inspect(*sys.argv[1:]),indent=2))
