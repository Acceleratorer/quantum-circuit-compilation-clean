"""Official Chemistry coefficient metrics with identical verified loader payloads."""
from dataclasses import replace
import hashlib
import json
import math
from pathlib import Path
import sys

import kickmix as km
import numpy as np


def main():
    root=Path('tmp/exp309');screen=json.loads((root/'summary.json').read_text())
    audit=json.loads(Path('tmp/exp308/server_candidate/archive_audit.json').read_text())
    baseline_path=Path('tmp/exp258/inputs/submission.npz')
    assert hashlib.sha256(baseline_path.read_bytes()).hexdigest()==screen['baseline_npz_sha256']
    old=json.loads(Path('tmp/github_publish/evals/2026-12-21-exp258/chemistry_local_full.json').read_text())
    assert old['status']=='PASS' and old['verified_shots']==78016
    sys.path.insert(0,'tmp/competition_data_refresh/verifiers/dfthcsos')
    import verify
    baseline=verify.load_inputs(baseline_path)
    with np.load(baseline_path,allow_pickle=False) as z:words=z['angle_words'];edges=z['tree_edges']
    baseline_metrics=verify.evaluate_words(baseline,words,edges,7)
    assert verify.passes_accuracy(baseline_metrics)
    baseline_cost=verify.score_from_metrics(baseline_metrics,old['resources'])
    assert math.isclose(baseline_cost,old['score'],rel_tol=1e-12)
    output=dict(status='running',baseline_cost=baseline_cost,baseline_metrics=baseline_metrics,
                retained_native_receipt_shots=78016,loader_simulation_repeated=False,sources=[])
    for item in screen['sources']:
        label='kozy_q33' if item['notebook'].startswith('kozykappa/') else 'wellkilo_v11'
        directory=root/label;path=directory/'submission.npz'
        assert hashlib.sha256(path.read_bytes()).hexdigest()==item['npz_sha256']
        circuits=[]
        for row in item['loaders']:
            name=f"angle_k_{row['slot']}.kmb";circuit_path=directory/name
            assert hashlib.sha256(circuit_path.read_bytes()).hexdigest()==row['sha256']==audit['member_hashes']['dfthcsos/'+name]
            circuits.append(km.Circuit.from_file(circuit_path,format='kmb'))
        with np.load(path,allow_pickle=False) as z:
            assert np.array_equal(z['angle_words'],words) and np.array_equal(z['tree_edges'],edges)
        params=verify.load_factorization(path);params.update(verify.load_fixed_shifts())
        w,W,S,beta=verify.native_inputs(params)
        assert np.array_equal(S,baseline.S) and beta==baseline.beta_1
        current=replace(baseline,factorization_file=path,params=params,w=w,W=W,S=S,beta_1=beta)
        metrics=verify.evaluate_words(current,words,edges,7)
        resources=verify.resource_costs(current,circuits,7,old['resources']['angles_toffoli'])
        assert resources==old['resources']
        cost=verify.score_from_metrics(metrics,resources)
        gain=33.68499*((baseline_cost/cost)**(1/3)-1) if math.isfinite(cost) else None
        output['sources'].append(dict(notebook=item['notebook'],npz_sha256=item['npz_sha256'],metrics=metrics,
                                      passes_accuracy=bool(verify.passes_accuracy(metrics)),score=cost if math.isfinite(cost) else None,
                                      rejection_reason=verify.rejection_reason(metrics,resources),identical_loader_hashes=15,
                                      conditional_aggregate_gain=gain,below_half_display_unit=gain is not None and abs(gain)<.000005,
                                      simulation_resource_provenance='Identical retained loader bytes, shapes and native resource receipt; no simulation repeated',
                                      aggregate_gain_is_projection=True))
        (root/'coefficients.json').write_text(json.dumps(output,indent=2)+'\n')
        print(json.dumps(output['sources'][-1]),flush=True)
    output['status']='complete';(root/'coefficients.json').write_text(json.dumps(output,indent=2)+'\n')


if __name__=='__main__':main()
