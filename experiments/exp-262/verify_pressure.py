"""Check that the only structural elision interval misses earlier width pressure."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

from scan import scan,cancel
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-261'))
from rank_witness import pivots,Found
from features import trace


def run(source,witness,output):
    destination=Path(output);assert not destination.exists(),'Preserve prior pressure record'
    original=Path(source).read_text();report=scan(original)
    assert report['candidate_count']==1
    text,_=cancel(original)
    fixture=json.loads(Path(witness).read_text())
    xs=np.asarray(fixture['x_values'],dtype=np.uint64)
    assert len(xs)==37 and np.all((xs>=1)&(xs<=3133452))
    full=(1<<len(xs))-1;proof={}
    def observe(line,op,q):
        if op not in ('CCX','CSWAP'):return
        columns=[full]+list(q)
        if len(pivots(columns))!=37:return
        rows=[sum(((v>>i)&1)<<j for j,v in enumerate(columns)) for i in range(37)]
        assert len(pivots(rows))==37
        proof.update(line_zero_based=line,augmented_rank=37,minor_rows_as37bit_integers=rows)
        raise Found
    try:trace(text,xs,observer=observe)
    except Found:pass
    first=min(c['start'] for c in report['candidates'])
    assert proof and proof['line_zero_based']<first
    proof.update(preprocessed_kmx_sha256=report['preprocessed_kmx_sha256'],
                 input_fixture_sha256=hashlib.sha256(Path(witness).read_bytes()).hexdigest(),
                 x_values=xs.tolist(),first_structural_elision_line=first,
                 consequence='Rewriting only this later interval leaves an earlier affine-dimension36 state unchanged')
    destination.write_text(json.dumps(proof,indent=2)+'\n')
    print(json.dumps({k:v for k,v in proof.items() if k not in ('x_values','minor_rows_as37bit_integers')}),flush=True)


if __name__=='__main__':run(*sys.argv[1:])
