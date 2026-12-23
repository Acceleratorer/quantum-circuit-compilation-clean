"""Existing exact rewrite templates and an affine-width gate on the new V11 hash."""
import hashlib
import io
import json
from pathlib import Path
import sys

import kickmix as km
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'exp-255'))
from merge import run as rewrite
sys.path.insert(0,str(HERE.parent/'exp-261'))
from rank_witness import pivots,Found,trace

SOURCE='3366a5da95bb4a8001f0c694056252d2ff05eb66c43d5482131431588d046b0a'


def main():
    source=Path('tmp/exp306/wellkilo_v11/invsqrt.kmb')
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE
    root=Path('tmp/exp310');root.mkdir(exist_ok=False)
    rewrite(source,root/'rewrites')
    circuit=km.Circuit.from_file(source,format='kmb');stream=io.BytesIO();circuit.to_file(stream,format='kmx')
    text=stream.getvalue().decode()
    fixture=HERE.parents[1]/'evals/2026-12-21-exp261/witness.json'
    xs=np.asarray(json.loads(fixture.read_text())['x_values'],dtype=np.uint64)
    assert len(xs)==37 and np.all((xs>=1)&(xs<=3133452))
    full=(1<<len(xs))-1;proof={}
    def observe(line,op,q):
        if op not in ('CCX','CSWAP'):return
        columns=[full]+list(q)
        if len(pivots(columns))!=37:return
        rows=[sum(((column>>i)&1)<<j for j,column in enumerate(columns)) for i in range(37)]
        assert len(pivots(rows))==37
        proof.update(line_zero_based=line,operation=op,augmented_rank=37,minor_rows_as37bit_integers=rows)
        raise Found
    try:trace(text,xs,observer=observe)
    except Found:pass
    record=dict(source_sha256=SOURCE,fixture_sha256=hashlib.sha256(fixture.read_bytes()).hexdigest(),
                measurement_history='every HMR result0',x_values=xs.tolist(),witness_found=bool(proof),**proof,
                scope='A positive minor constrains affine encodings of the same intermediate logical functions only; not a general quantum-width bound. No witness is not an upper bound.')
    (root/'width_gate.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({k:v for k,v in record.items() if k not in ('x_values','minor_rows_as37bit_integers')}),flush=True)


if __name__=='__main__':main()
