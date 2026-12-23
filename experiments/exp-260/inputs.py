"""Prepare whole-domain phase data for the new retained public InvSqrt."""
import hashlib
import io
import json
from pathlib import Path
import sys

import kickmix as km
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-257'))
from features import trace,official

SHA='41ac27107e5494356d00fc8f5533ee6ef4729b0d3546183e10b5016c8806f18b'


def run(source,verifier_dir,output):
    root=Path(output);assert not root.exists(),'Use a new output directory'
    root.mkdir(parents=True)
    assert hashlib.sha256(Path(source).read_bytes()).hexdigest()==SHA
    c=km.Circuit.from_file(source,format='kmb');stream=io.BytesIO();c.to_file(stream,format='kmx')
    text=stream.getvalue().decode();(root/'source.kmx').write_text(text)
    verifier=official(verifier_dir)
    spec=verifier.ProblemSpecInvSqrt.for_n_p(10)
    xs=np.arange(1,spec.max_x+1,dtype=np.uint64)
    result=trace(text,xs)
    target,tol=verifier.reference_values(spec,xs)
    with np.errstate(over='ignore'):error=(result['phase']-target).view(np.int64).astype(float)*2.**-64
    tolerance=tol.astype(float)*2.**-64
    assert np.all(np.abs(error)<=tolerance)
    np.savez_compressed(root/'features.npz',F=result['F'],base_error_turns=error,
                        tolerance_turns=tolerance,coeff_turns=result['coeff_turns'],rotation_lines=result['rotation_lines'])
    record=dict(source_sha256=SHA,source_kmx_sha256=hashlib.sha256((root/'source.kmx').read_bytes()).hexdigest(),
                feature_file_sha256=hashlib.sha256((root/'features.npz').read_bytes()).hexdigest(),
                input_count=len(xs),rotation_count=len(result['coeff_turns']),
                minimum_slack_turns=float(np.min(tolerance-np.abs(error))),
                worst_error_over_tolerance=float(np.max(np.abs(error)/tolerance)),
                scope='One fixed HMR0 branch across every legal x; not all measurement outcomes/native verification')
    (root/'metadata.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps(record),flush=True)


if __name__=='__main__':run(*sys.argv[1:])
