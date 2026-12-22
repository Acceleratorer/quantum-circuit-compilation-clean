"""Check transported-AND elision candidates against V11's earlier width witness."""
import hashlib
import io
import json
from pathlib import Path
import sys

import kickmix as km
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'exp-262'))
from scan import scan,cancel
sys.path.insert(0,str(HERE.parent/'exp-261'))
from rank_witness import pivots,Found,trace


def main():
    root=Path('tmp/exp310');output=root/'cache_gate.json';assert not output.exists()
    source=Path('tmp/exp306/wellkilo_v11/invsqrt.kmb')
    sha=hashlib.sha256(source.read_bytes()).hexdigest()
    assert sha=='3366a5da95bb4a8001f0c694056252d2ff05eb66c43d5482131431588d046b0a'
    circuit=km.Circuit.from_file(source,format='kmb');stream=io.BytesIO();circuit.to_file(stream,format='kmx')
    original=stream.getvalue().decode();screen=scan(original);text,_=cancel(original)
    xs=np.asarray(json.loads((root/'width_gate.json').read_text())['x_values'],dtype=np.uint64)
    full=(1<<len(xs))-1;proof={}
    def observe(line,op,q):
        if op not in ('CCX','CSWAP'):return
        columns=[full]+list(q)
        if len(pivots(columns))!=37:return
        rows=[sum(((column>>i)&1)<<j for j,column in enumerate(columns)) for i in range(37)]
        assert len(pivots(rows))==37
        proof.update(line_zero_based=line,augmented_rank=37,minor_rows=rows)
        raise Found
    try:trace(text,xs,observer=observe)
    except Found:pass
    assert proof
    late=all(c['start']>proof['line_zero_based'] for c in screen['candidates']) if screen['candidates'] else None
    cost=json.loads(Path('tmp/exp306/wellkilo_v11/all_x_one_shot.json').read_text())['score']
    report=dict(source_sha256=sha,candidate_count=screen['candidate_count'],structural_screen=screen,preprocessed_width_witness=proof,
                all_candidates_after_width_witness=late,
                elision_alone_leaves_earlier_affine_width_obstruction=late,
                qubit_cost_budgets_from_one_shot_estimate=[dict(qubits=q,maximum_toffoli_equivalent_for_equal_component_cost=cost/q) for q in (35,34,33,32,30,28)],
                input_cost_is_one_shot_estimate=True,
                scope='Only the existing transported-affine-control, fanout-only AND template is screened. Candidate phase/cleanup equivalence is not proved. This does not exclude other nonlinear or scheduling changes.')
    output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('structural_screen','preprocessed_width_witness','qubit_cost_budgets_from_one_shot_estimate')}),flush=True)
    print(json.dumps({'candidate_count':screen['candidate_count'],'earlier_witness_line':proof['line_zero_based']}),flush=True)


if __name__=='__main__':main()
