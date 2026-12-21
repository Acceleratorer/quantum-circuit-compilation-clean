"""Witness a lower bound for affine encodings of one InvSqrt intermediate state."""
import hashlib
import io
import json
from pathlib import Path
import sys

import kickmix as km
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-257'))
from features import trace


def pivots(columns):
    basis={}
    for value in columns:
        while value:
            index=value.bit_length()-1
            if index not in basis:
                basis[index]=value
                break
            value^=basis[index]
    return sorted(basis)


class Found(Exception):pass


def run(source,output):
    root=Path(output);assert not root.exists(),'Use a new output directory'
    root.mkdir(parents=True)
    sha=hashlib.sha256(Path(source).read_bytes()).hexdigest()
    assert sha=='41ac27107e5494356d00fc8f5533ee6ef4729b0d3546183e10b5016c8806f18b'
    c=km.Circuit.from_file(source,format='kmb');stream=io.BytesIO();c.to_file(stream,format='kmx')
    text=stream.getvalue().decode()
    xs=np.unique(np.r_[np.arange(1,1025),np.random.default_rng(261).integers(1,3133453,size=4096)]).astype(np.uint64)
    full=(1<<len(xs))-1
    witness={};maximum=22
    def observe(line,op,q):
        nonlocal maximum
        if op not in ('CCX','CSWAP'):return
        selected=pivots([full]+list(q));dimension=len(selected)-1
        maximum=max(maximum,dimension)
        if dimension==36:
            witness.update(line=line,op=op,x_values=xs[selected].tolist())
            raise Found
    try:trace(text,xs,observer=observe)
    except Found:pass
    if not witness:
        record=dict(status='no_full_dimension_witness_found',sample_count=len(xs),maximum_sampled_affine_dimension=maximum,
                    scope='Sampled HMR0 path only; absence is not an upper bound')
    else:
        chosen=np.asarray(witness['x_values'],dtype=np.uint64)
        small_full=(1<<len(chosen))-1
        verified={}
        def verify(line,op,q):
            if line!=witness['line']:return
            columns=[small_full]+list(q)
            assert len(pivots(columns))==37 and len(chosen)==37
            verified.update(rows=[sum(((column>>i)&1)<<j for j,column in enumerate(columns)) for i in range(37)])
            raise Found
        try:trace(text,chosen,observer=verify)
        except Found:pass
        assert verified
        # Independent row-space elimination verifies the transposed minor too.
        assert len(pivots(verified['rows']))==37
        record=dict(status='affine_dimension36_witness',source_sha256=sha,measurement_history='every HMR result0',
                    sample_count=len(xs),line_zero_based=witness['line'],operation=witness['op'],
                    x_values=chosen.tolist(),minor_rows_as37bit_integers=verified['rows'],augmented_rank=37,
                    consequence='At least36 computational wires for an affine encoding of these same logical functions at this point; not a global quantum width lower bound')
    (root/'witness.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({k:v for k,v in record.items() if k not in ('x_values','minor_rows_as37bit_integers')}),flush=True)


if __name__=='__main__':run(*sys.argv[1:])
