"""Check the post-rounding weight refit and measure its mixed table ranks."""
from pathlib import Path
import io
import json
import sys
import zipfile
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-227'))
from budgets import table_rank


if __name__=='__main__':
    archive,verifier_dir,rounded,refit,destination = sys.argv[1:]
    sys.path.insert(0,verifier_dir)
    import verify
    with zipfile.ZipFile(archive) as z:
        p = dict(np.load(io.BytesIO(z.read('dfthcsos/submission.npz'))))
    data = np.load(rounded)
    trained = np.load(refit)
    words = np.concatenate([p['angle_words'][:76],data['angle_words']])
    updated = dict(p,W=trained['W'],H2_I=np.zeros((9,44)),U=data['U'],angle_words=words)
    metrics = verify.evaluate_words(verify.load_inputs(updated),words,p['tree_edges'],7)
    assert abs(metrics['error_2']-trained['error_2'])<1e-9
    payload,source = io.BytesIO(),io.BytesIO()
    np.savez(payload,**updated)
    with zipfile.ZipFile(source,'w') as z:
        z.writestr('dfthcsos/submission.npz',payload.getvalue())
    result = dict(metrics=metrics,table_rank=table_rank(source),accuracy_pass=bool(verify.passes_accuracy(metrics)))
    Path(destination).write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
