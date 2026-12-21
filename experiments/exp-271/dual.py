"""Numerical grouped-span dual witnesses for Chemistry exp-268 only."""
from pathlib import Path
import hashlib
import io
import json
import sys
import time
import zipfile
import numpy as np
from scipy.linalg import solve_triangular

SOURCE_SHA='06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30'
MAPPING_SHA='24cf4f9eae9a7ec8dcd6edb7dd86acaeec1976ae3c3121238bcfbdad8de78897'


def witnesses(r,a,groups,outside2):
    n=len(r)
    y=solve_triangular(r.T,np.eye(n),lower=True)
    identity=r.T@y-np.eye(n)
    b=y.T@a@y
    gram=y.T@y
    off=np.asarray(groups)[:,None]!=np.asarray(groups)[None,:]
    norms2=(np.diag(gram)[:,None]*np.diag(gram)[None,:]+gram*gram)/2
    ratios=np.where(off,b*b/norms2,-np.inf)
    i,j=map(int,np.unravel_index(np.argmax(ratios),ratios.shape))
    d=(np.outer(y[:,i],y[:,j])+np.outer(y[:,j],y[:,i]))/2
    inner=float(np.sum(a*d)); norm2=float(np.sum(d*d))
    np.testing.assert_allclose(inner,b[i,j],rtol=2e-9,atol=1e-10)
    np.testing.assert_allclose(norm2,norms2[i,j],rtol=2e-9,atol=1e-10)
    m=np.where(off,b,0.)
    aggregate=y@m@y.T
    aggregate_inner=float(np.sum(a*aggregate))
    aggregate_norm2=float(np.sum(aggregate*aggregate))
    # R.T D R must have zero within-group blocks for dual feasibility.
    transformed=r.T@aggregate@r
    within_max=float(np.max(np.abs(transformed[~off])))
    np.testing.assert_allclose(aggregate_inner,np.sum(b*m),rtol=2e-9,atol=1e-9)
    record=dict(identity_max_abs=float(np.max(np.abs(identity))),
                identity_frobenius=float(np.linalg.norm(identity)),
                ungrouped_span_floor_Ha=float(np.sqrt(outside2)),
                max_pair=dict(selected_indices=[i,j],source_groups=[int(groups[i]),int(groups[j])],
                              inner_formula=float(b[i,j]),inner_direct=inner,
                              norm_squared_formula=float(norms2[i,j]),norm_squared_direct=norm2,
                              added_error_squared=float(ratios[i,j]),
                              lower_bound_Ha=float(np.sqrt(outside2+ratios[i,j]))),
                aggregate=dict(inner_formula=float(np.sum(b*m)),inner_direct=aggregate_inner,
                               norm_squared_direct=aggregate_norm2,
                               added_error_squared=aggregate_inner**2/aggregate_norm2,
                               lower_bound_Ha=float(np.sqrt(outside2+aggregate_inner**2/aggregate_norm2)),
                               transformed_within_group_max_abs=within_max,
                               transformed_vs_M_max_abs=float(np.max(np.abs(transformed-m)))))
    return record,y[:,[i,j]],m


def run():
    root=Path('tmp/exp271'); assert not (root/'summary.json').exists()
    root.mkdir(parents=True,exist_ok=True)
    started=time.perf_counter()
    sys.path.insert(0,'tmp/competition_data_refresh/verifiers/dfthcsos')
    import verify
    from scoreinfra.dfthc_math import reconstruct_u_vectors
    mapping_path=Path('tmp/exp268/b126_mapping.npz')
    assert hashlib.sha256(mapping_path.read_bytes()).hexdigest()==MAPPING_SHA
    with np.load(mapping_path) as table:
        selected=np.unique(table['mapping']); permutation=table['target_to_source_groups']
        np.testing.assert_array_equal(selected,np.sort(table['selected_unique']))
        assert np.all(table['mapping']//127==permutation[:,None])
    with zipfile.ZipFile('tmp/exp258/submission.zip') as archive:
        raw=archive.read('dfthcsos/submission.npz')
    assert hashlib.sha256(raw).hexdigest()==SOURCE_SHA
    p=dict(np.load(io.BytesIO(raw)))
    inputs=verify.load_inputs(p)
    vectors=reconstruct_u_vectors(p['angle_words']/64,p['tree_edges'])[76:]
    vectors/=np.linalg.norm(vectors,axis=1,keepdims=True)
    i,j=np.tril_indices(76); scale=np.where(i==j,1.,np.sqrt(2.))
    e=(vectors[selected][:,i]*vectors[selected][:,j]*scale).T
    target=inputs.ref['tei'][i[:,None],j[:,None],i,j]*scale[:,None]*scale
    shift=np.outer(inputs.S[i,j]*scale,i==j);target+=(shift+shift.T)/2
    q,r=np.linalg.qr(e,mode='reduced')
    a=q.T@target@q
    outside2=float(np.linalg.norm(target-q@a@q.T)**2)
    setup=time.perf_counter()-started
    record,pair_y,m=witnesses(r,a,selected//127,outside2)
    record['max_pair']['source_leaf_ids']=selected[record['max_pair']['selected_indices']].tolist()
    lower=max(record['max_pair']['lower_bound_Ha'],record['aggregate']['lower_bound_Ha'])
    record.update(source_npz_sha256=SOURCE_SHA,mapping_npz_sha256=MAPPING_SHA,
                  source_groups=(selected//127).tolist(),selected_source_leaf_ids=selected.tolist(),
                  target_to_source_groups=permutation.tolist(),selected_unique=len(selected),
                  strongest_lower_bound_Ha=lower,exceeds_20mHa=lower>.02,
                  setup_seconds=setup,elapsed_seconds=time.perf_counter()-started,
                  scope='Numerical necessary lower bound for this fixed selected dictionary with grouped block-diagonal coefficients; PSD and rank relaxed',
                  caveat='Floating-point witness, not a formal rational certificate; no optimization, fit or compile')
    np.savez(root/'witnesses.npz',pair_y=pair_y,aggregate_M=m,selected_source_leaf_ids=selected)
    record['witness_npz_sha256']=hashlib.sha256((root/'witnesses.npz').read_bytes()).hexdigest()
    (root/'summary.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({k:v for k,v in record.items() if k not in {'source_groups','selected_source_leaf_ids'}},indent=2))


if __name__=='__main__':run()
