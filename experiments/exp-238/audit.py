"""Official word evaluation and code-bit checks for the discrete fit."""
import io
import json
from pathlib import Path
import sys
import zipfile
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-227'))
from budgets import table_rank


def audit(archive,verifier_dir,edited,refit,destination):
    sys.path.insert(0,verifier_dir)
    import verify
    with zipfile.ZipFile(archive) as z:
        p = dict(np.load(io.BytesIO(z.read('dfthcsos/submission.npz'))))
    data = np.load(edited)
    trained = np.load(refit)
    words = data['angle_words']
    assert words.shape==(1219,75)
    assert not ((words.astype(int)^p['angle_words'].astype(int))&0x63).any()
    updated = dict(p,W=trained['W'],H2_I=np.zeros((9,44)),angle_words=words)
    metrics = verify.evaluate_words(verify.load_inputs(updated),words,p['tree_edges'],7)
    assert abs(metrics['error_2']-trained['error_2'])<1e-9
    payload,source = io.BytesIO(),io.BytesIO()
    np.savez(payload,**updated)
    with zipfile.ZipFile(source,'w') as z:
        z.writestr('dfthcsos/submission.npz',payload.getvalue())
    ranks = table_rank(source)
    baseline = table_rank(archive)
    result = dict(metrics=metrics,table_rank=ranks,parent_table_rank=baseline,
                  mixed_rank_matches=bool(ranks==baseline),preserved_bits=[0,1,5,6],
                  accuracy_pass=bool(verify.passes_accuracy(metrics)),
                  changed_entries=int((words!=p['angle_words']).sum()))
    Path(destination).write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    audit(*sys.argv[1:])
