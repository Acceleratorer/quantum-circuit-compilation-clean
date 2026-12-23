"""Bounded numerical PCG dual witness search for the exp-268 Chemistry dictionary."""
from pathlib import Path
import hashlib
import io
import json
import sys
import time
import zipfile
import numpy as np
from scipy.linalg import cho_factor, cho_solve, solve_triangular

sys.path.insert(0,str(Path(__file__).parents[1]/'exp-271'))
from dual import SOURCE_SHA,MAPPING_SHA


def bounded_pcg(h,c,groups,max_iterations=300,seconds=60.,stop_added_error2=np.inf):
    off=groups[:,None]!=groups[None,:]
    blocks=[np.flatnonzero(groups==g) for g in np.unique(groups)]
    inverses=[cho_solve(cho_factor(h[np.ix_(b,b)],lower=True),np.eye(len(b))) for b in blocks]
    def project(m): return np.where(off,(m+m.T)/2,0.)
    def operator(m): return project(h@m@h)
    def precondition(r):
        z=np.zeros_like(r)
        for i,a in enumerate(blocks):
            for j in range(i+1,len(blocks)):
                b=blocks[j]
                value=inverses[i]@r[np.ix_(a,b)]@inverses[j]
                z[np.ix_(a,b)]=value;z[np.ix_(b,a)]=value.T
        return z
    def check(m,iteration):
        km=operator(m)
        inner=float(np.sum(c*m));norm2=float(np.sum(m*km))
        residual=float(np.linalg.norm(c-km))
        ratio=inner*inner/norm2 if norm2>0 else 0.
        return dict(iteration=iteration,elapsed_seconds=time.perf_counter()-started,
                    true_residual_norm=residual,true_relative_residual=residual/base,
                    witness_inner=inner,witness_norm_squared=norm2,added_error_squared=ratio)
    started=time.perf_counter();base=float(np.linalg.norm(c))
    assert base>0
    best=c.copy();records=[check(best,0)];best_record=records[0]
    m=np.zeros_like(c);r=c.copy();z=precondition(r);p=z.copy();rz=float(np.sum(r*z))
    reason='iteration_limit';last=0
    for iteration in range(1,max_iterations+1):
        if time.perf_counter()-started>=seconds-1:
            reason='time_limit';break
        ap=operator(p);den=float(np.sum(p*ap))
        assert den>0 and rz>0
        alpha=rz/den;m=project(m+alpha*p);r=project(r-alpha*ap)
        last=iteration
        if iteration%10==0 or iteration==max_iterations or np.linalg.norm(r)<1e-11*base:
            row=check(m,iteration);records.append(row)
            print(json.dumps(row),flush=True)
            if row['added_error_squared']>best_record['added_error_squared']:
                best=m.copy();best_record=row
            if row['added_error_squared']>stop_added_error2:
                reason='witness_exceeds_gate';break
            if row['true_relative_residual']<1e-9:
                reason='residual_tolerance';break
            # Replace recursive residual with the true residual every monitor step.
            r=project(c-operator(m))
        z=precondition(r);next_rz=float(np.sum(r*z))
        if next_rz<=0:
            reason='zero_preconditioned_residual';break
        p=project(z+(next_rz/rz)*p);rz=next_rz
    if last and records[-1]['iteration']!=last:
        row=check(m,last);records.append(row)
        if row['added_error_squared']>best_record['added_error_squared']:
            best=m.copy();best_record=row
    return best,dict(stop_reason=reason,iterations=last,monitor=records,best_monitor=best_record,
                     iteration_seconds=time.perf_counter()-started,
                     preconditioner='Cross-group block: Hgg^-1 residual_gh Hhh^-1')


def run(mapping_path=Path('tmp/exp268/b126_mapping.npz'),root=Path('tmp/exp272'),mapping_sha=MAPPING_SHA):
    assert not (root/'summary.json').exists();root.mkdir(parents=True,exist_ok=True)
    started=time.perf_counter()
    sys.path.insert(0,'tmp/competition_data_refresh/verifiers/dfthcsos')
    import verify
    from scoreinfra.dfthc_math import reconstruct_u_vectors
    assert hashlib.sha256(mapping_path.read_bytes()).hexdigest()==mapping_sha
    with np.load(mapping_path) as data:selected=np.unique(data['mapping'])
    with zipfile.ZipFile('tmp/exp258/submission.zip') as archive:raw=archive.read('dfthcsos/submission.npz')
    assert hashlib.sha256(raw).hexdigest()==SOURCE_SHA
    params=dict(np.load(io.BytesIO(raw)));inputs=verify.load_inputs(params)
    u=reconstruct_u_vectors(params['angle_words']/64,params['tree_edges'])[76:]
    u/=np.linalg.norm(u,axis=1,keepdims=True)
    i,j=np.tril_indices(76);scale=np.where(i==j,1.,np.sqrt(2.))
    e=(u[selected][:,i]*u[selected][:,j]*scale).T
    target=inputs.ref['tei'][i[:,None],j[:,None],i,j]*scale[:,None]*scale
    shift=np.outer(inputs.S[i,j]*scale,i==j);target+=(shift+shift.T)/2
    q,r=np.linalg.qr(e,mode='reduced');a=q.T@target@q
    outside2=float(np.linalg.norm(target-q@a@q.T)**2)
    y=solve_triangular(r.T,np.eye(len(r)),lower=True)
    h=y.T@y;groups=selected//127;off=groups[:,None]!=groups[None,:]
    c=np.where(off,y.T@a@y,0.);c=(c+c.T)/2
    setup=time.perf_counter()-started
    print(json.dumps(dict(stage='setup',setup_seconds=setup,source_floor_Ha=float(np.sqrt(outside2)))),flush=True)
    m,record=bounded_pcg(h,c,groups,stop_added_error2=.02**2-outside2)
    d=y@m@y.T
    inner=float(np.sum(a*d));norm2=float(np.sum(d*d))
    transformed=r.T@d@r
    assert np.max(np.abs(transformed[~off])) <= 1e-8*max(1.,float(np.max(np.abs(m))))
    formula_inner=float(np.sum(c*m));formula_norm2=float(np.sum(m*(h@m@h)))
    np.testing.assert_allclose(inner,formula_inner,rtol=2e-8,atol=1e-10)
    np.testing.assert_allclose(norm2,formula_norm2,rtol=2e-8,atol=1e-10)
    lower=float(np.sqrt(outside2+inner*inner/norm2))
    record.update(source_npz_sha256=SOURCE_SHA,mapping_npz_sha256=mapping_sha,mapping_path=str(mapping_path),
                  selected_unique=len(selected),source_groups=groups.tolist(),
                  selected_source_leaf_ids=selected.tolist(),source_span_floor_Ha=float(np.sqrt(outside2)),
                  witness_inner_direct=inner,witness_inner_formula=formula_inner,
                  witness_norm_squared_direct=norm2,witness_norm_squared_formula=formula_norm2,
                  strongest_validated_lower_bound_Ha=lower,exceeds_20mHa=lower>.02,
                  transformed_within_group_max_abs=float(np.max(np.abs(transformed[~off]))),
                  transformed_vs_M_max_abs=float(np.max(np.abs(transformed-m))),
                  inverse_identity_max_abs=float(np.max(np.abs(r.T@y-np.eye(len(r))))),
                  setup_seconds=setup,elapsed_seconds=time.perf_counter()-started,
                  scope='Finite numerical grouped-span dual witness; PSD and factor rank relaxed, only the pinned selected dictionary',
                  caveat='Not a formal rational certificate; no factor fitting, compilation or other mapping')
    np.savez(root/'witness.npz',M=m,selected_source_leaf_ids=selected)
    record['witness_npz_sha256']=hashlib.sha256((root/'witness.npz').read_bytes()).hexdigest()
    (root/'summary.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps({k:v for k,v in record.items() if k not in {'monitor','source_groups','selected_source_leaf_ids'}},indent=2))


if __name__=='__main__':run()
