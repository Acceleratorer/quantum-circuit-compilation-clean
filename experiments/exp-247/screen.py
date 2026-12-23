"""Screen physically equivalent Chemistry tables by mixed output ranks."""
import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile
import numpy as np
from gauge import equivalent_words

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-227'))
from budgets import table_rank


def rank(params,words):
    payload,source = io.BytesIO(),io.BytesIO()
    np.savez(payload,**dict(params,angle_words=words))
    with zipfile.ZipFile(source,'w') as z:
        z.writestr('dfthcsos/submission.npz',payload.getvalue())
    return table_rank(source)


def run(archive,verifier_dir,output):
    sys.path.insert(0,verifier_dir)
    from scoreinfra.dfthc_math import reconstruct_u_vectors
    with zipfile.ZipFile(archive) as z:
        raw = z.read('dfthcsos/submission.npz')
        p = dict(np.load(io.BytesIO(raw)))
    words,edges = p['angle_words'].astype(np.int64),p['tree_edges']
    assert words.shape==(1219,75)
    reference = reconstruct_u_vectors(words/64,edges)
    baseline = rank(p,words)
    rows,variants,seen = [],{},set()
    selections = [('first_msb_zero',[0])]
    selections += [(f'prefix_{k}',list(range(k))) for k in range(5,76,5)]
    selections += [(f'single_{k}',[k]) for k in range(1,75)]
    for name,selected in selections:
        changed,signs = equivalent_words(words,edges,selected)
        digest = hashlib.sha256(changed.tobytes()).hexdigest()
        if digest in seen: continue
        seen.add(digest)
        reconstructed = reconstruct_u_vectors(changed/64,edges)
        maximum = float(np.max(np.abs(reconstructed-reference*signs[:,None])))
        assert maximum<1e-12
        delta = (words^changed).reshape(len(words),15,5)
        delta[:,1:] ^= delta[:,:-1].copy()
        affected = np.flatnonzero(np.any(delta,axis=(0,2))).tolist()
        ranks = rank(p,changed)
        row = dict(name=name,folded_angles=selected,word_sha256=digest,
                   changed_entries=int(np.count_nonzero(words!=changed)),
                   affected_slots=affected,max_vector_difference=maximum,ranks=ranks)
        rows.append(row)
        variants[name] = changed
    rows.sort(key=lambda r:(r['ranks']['total'],len(r['affected_slots']),r['changed_entries']))
    root = Path(output)
    assert not root.exists(),'Use a new output directory'
    root.mkdir(parents=True)
    keep = {r['name'] for r in rows[:5]}|{'first_msb_zero','prefix_5','prefix_75'}
    for name in keep:
        if name in variants: np.savez(root/f'{name}.npz',**dict(p,angle_words=variants[name]))
    report = dict(source_npz_sha256=hashlib.sha256(raw).hexdigest(),baseline=baseline,
                  first_angle_msb_count=int(np.count_nonzero(words[:,0]&64)),variants=rows)
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(dict(baseline=baseline,unique_variants=len(rows),best=rows[:5])),flush=True)


if __name__=='__main__': run(*sys.argv[1:])
