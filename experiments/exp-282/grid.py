"""Bounded exact seven-bit Chemistry angle-coordinate descent, fixed W."""
from pathlib import Path
import argparse
import hashlib
import json
import sys
import time
import numpy as np

INITIAL_SHA='84721bcf4ad2a74d4faa78730dbfcc2f4209147686a506a349cb717ff1928e8a'
BASELINE_SHA='06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30'


def packed_rows(vectors):
    i,j=np.tril_indices(vectors.shape[-1])
    return vectors[:,i]*vectors[:,j]*np.where(i==j,1.,np.sqrt(2.))


def exact_changes(residual,b,d,gamma,res_b=None):
    """Columns are independent proposals; returned deltas change ||Res||F²."""
    if res_b is None:res_b=residual@b
    res_d=residual@d
    dd=np.sum(d*d,axis=0);bd=np.sum(b*d,axis=0);bb=np.sum(b*b,axis=0)
    return (4*np.sum(d*res_b,axis=0)+2*gamma*np.sum(d*res_d,axis=0)
            +2*bb*dd+2*bd*bd+4*gamma*bd*dd+gamma*gamma*dd*dd)


def factors(dictionary,weights):
    return np.array([dictionary[g*weights.shape[1]:(g+1)*weights.shape[1]].T@weights[g]
                     for g in range(len(weights))])


def optimize(words,weights,edges,target,decode,max_steps=30,seconds=90.,seed=282,selection_callback=None):
    words=words.copy();vectors=decode(words/64,edges);dictionary=packed_rows(vectors)
    # X[g] is pairdimension x copies.
    x=factors(dictionary,weights)
    flat=x.transpose(1,0,2).reshape(len(target),-1)
    residual=flat@flat.T-target
    initial=float(np.linalg.norm(residual));error2=initial*initial
    rng=np.random.default_rng(seed);history=[];start=time.perf_counter();rounds=[]
    last_round=0.;reason='accepted_step_limit'
    for iteration in range(max_steps):
        elapsed=time.perf_counter()-start
        # Leave room for the next dense batch; final checks are outside this budget.
        if elapsed>=seconds-max(10.,2*last_round):reason='time_limit_guard';break
        tick=time.perf_counter()
        coordinates=rng.choice(words.size,size=min(512,words.size),replace=False)
        row_ids=coordinates//words.shape[1];cols=coordinates%words.shape[1]
        unique,inverse=np.unique(row_ids,return_inverse=True)
        b_unique=np.empty((len(target),len(unique)))
        gamma_unique=np.empty(len(unique))
        for g in np.unique(unique//weights.shape[1]):
            selected=np.flatnonzero(unique//weights.shape[1]==g)
            local=unique[selected]%weights.shape[1]
            w=weights[g,local]
            b_unique[:,selected]=x[g]@w.T
            gamma_unique[selected]=np.sum(w*w,axis=1)
        res_b_unique=residual@b_unique
        # Official decoder directly handles all ±1 integer-grid candidates.
        proposed=np.repeat(words[row_ids],2,axis=0)
        changed_cols=np.repeat(cols,2);directions=np.tile([-1,1],len(coordinates))
        proposed[np.arange(len(proposed)),changed_cols]=(proposed[np.arange(len(proposed)),changed_cols]+directions)%128
        new_vectors=decode(proposed/64,edges)
        d=(packed_rows(new_vectors)-np.repeat(dictionary[row_ids],2,axis=0)).T
        where=np.repeat(inverse,2)
        selection_metadata=None
        if selection_callback is None:
            linear=4*np.sum(d*res_b_unique[:,where],axis=0)
            chosen=np.argsort(linear,kind='stable')[:min(128,len(linear))]
            delta=exact_changes(residual,b_unique[:,where[chosen]],d[:,chosen],
                                gamma_unique[where[chosen]],res_b_unique[:,where[chosen]])
        else:
            b_full=b_unique[:,where];gamma_full=gamma_unique[where];res_b_full=res_b_unique[:,where]
            queried=[];evaluated=[]
            def exact_for_indices(indices):
                indices=np.asarray(indices,dtype=int)
                assert indices.ndim==1 and len(indices)>0 and len(np.unique(indices))==len(indices)
                assert np.all((indices>=0)&(indices<len(where)))
                assert not set(map(int,indices)).intersection(queried),'Duplicate exact proposal query'
                values=exact_changes(residual,b_full[:,indices],d[:,indices],gamma_full[indices],res_b_full[:,indices])
                queried.extend(map(int,indices));evaluated.extend(map(float,values))
                return values
            chosen,delta,selection_metadata=selection_callback(residual,b_full,d,gamma_full,res_b_full,exact_for_indices)
            chosen=np.asarray(chosen,dtype=int);delta=np.asarray(delta,dtype=float)
            np.testing.assert_array_equal(chosen,np.asarray(queried))
            np.testing.assert_array_equal(delta,np.asarray(evaluated))
            assert len(chosen)>0 and np.all(np.isfinite(delta))
        winner_local=int(np.argmin(delta));winner=int(chosen[winner_local]);change=float(delta[winner_local])
        round_record=dict(round=iteration+1,sampled_coordinates=len(coordinates),
                          proposed_moves=len(proposed),exact_scored=len(chosen),best_squared_error_change=change)
        if selection_metadata is not None:round_record['selection']=selection_metadata
        rounds.append(round_record)
        if change>=-1e-13:
            reason='no_improvement_in_bounded_sample';round_record['seconds']=time.perf_counter()-tick;break
        row=int(np.repeat(row_ids,2)[winner]);col=int(changed_cols[winner]);direction=int(directions[winner])
        group,local=divmod(row,weights.shape[1]);step=d[:,winner];b=b_unique[:,where[winner]]
        gamma=float(gamma_unique[where[winner]])
        residual+=np.outer(b,step)+np.outer(step,b)+gamma*np.outer(step,step)
        x[group]+=np.outer(step,weights[group,local])
        old_word=int(words[row,col]);words[row,col]=(old_word+direction)%128
        vectors[row]=new_vectors[winner];dictionary[row]+=step
        error2+=change
        actual2=float(np.sum(residual*residual))
        np.testing.assert_allclose(actual2,error2,atol=2e-11,rtol=2e-9)
        last_round=time.perf_counter()-tick;round_record['seconds']=last_round
        history.append(dict(accepted_step=len(history)+1,body_row=row,angle_column=col,direction=direction,
                            old_word=old_word,new_word=int(words[row,col]),exact_squared_error_change=change,
                            error2_Ha=float(np.sqrt(actual2)),elapsed_seconds=time.perf_counter()-start))
        print(json.dumps(history[-1]),flush=True)
    optimization_seconds=time.perf_counter()-start
    # Independently redecode ALL rows and reconstruct X and the dense tensor.
    final_vectors=decode(words/64,edges);final_dictionary=packed_rows(final_vectors)
    final_x=factors(final_dictionary,weights)
    final_flat=final_x.transpose(1,0,2).reshape(len(target),-1)
    direct=final_flat@final_flat.T-target
    final=float(np.linalg.norm(direct))
    np.testing.assert_allclose(direct,residual,atol=2e-11,rtol=2e-8)
    np.testing.assert_allclose(final,np.sqrt(error2),atol=2e-10,rtol=2e-9)
    return words,final_vectors,dict(initial_error2_Ha=initial,final_direct_error2_Ha=final,
            predicted_final_error2_Ha=float(np.sqrt(error2)),accepted_steps=len(history),
            optimization_seconds=optimization_seconds,stop_reason=reason,steps=history,rounds=rounds,
            final_residual_max_update_disagreement=float(np.max(np.abs(direct-residual))),
            priority=('512 random coordinates; official ±1 decode; first-order residual term ranks up to128 exact proposals'
                      if selection_callback is None else 'Optional on-demand selection callback; see per-round certificate'))


def run(max_steps=30):
    root=Path('tmp/exp282');assert not (root/'summary.json').exists();root.mkdir(parents=True,exist_ok=True)
    started=time.perf_counter()
    initial_path=Path('tmp/exp245/quantized.npz');baseline_path=Path('tmp/exp258/inputs/submission.npz')
    assert hashlib.sha256(initial_path.read_bytes()).hexdigest()==INITIAL_SHA
    assert hashlib.sha256(baseline_path.read_bytes()).hexdigest()==BASELINE_SHA
    initial=dict(np.load(initial_path));baseline=dict(np.load(baseline_path))
    assert initial['angle_words'].shape==(1386,75) and initial['W'].shape==(22,63,19)
    assert np.all((initial['angle_words']>=0)&(initial['angle_words']<128))
    sys.path.insert(0,'tmp/competition_data_refresh/verifiers/dfthcsos')
    import verify
    from scoreinfra import dfthc_math
    inputs=verify.load_inputs(baseline)
    i,j=np.tril_indices(76);scale=np.where(i==j,1.,np.sqrt(2.))
    target=inputs.ref['tei'][i[:,None],j[:,None],i,j]*scale[:,None]*scale
    shift=np.outer(inputs.S[i,j]*scale,i==j);target+=(shift+shift.T)/2
    target_sha=hashlib.sha256(target.astype('<f8').tobytes()).hexdigest()
    vectors=dfthc_math.reconstruct_u_vectors(initial['angle_words']/64,baseline['tree_edges'])
    x=factors(packed_rows(vectors),initial['W']);flat=x.transpose(1,0,2).reshape(2926,-1)
    initial_error=float(np.linalg.norm(flat@flat.T-target))
    assert abs(initial_error-.326220116936)<2e-10,initial_error
    setup=time.perf_counter()-started
    print(json.dumps(dict(stage='initial_verified',error2_Ha=initial_error,setup_seconds=setup)),flush=True)
    words,vectors,report=optimize(initial['angle_words'],initial['W'],baseline['tree_edges'],target,
                                  dfthc_math.reconstruct_u_vectors,max_steps=max_steps)
    np.testing.assert_array_equal(initial['W'],np.load(initial_path)['W'])
    out=root/'best_body.npz'
    np.savez(out,angle_words=words,W=initial['W'],U=vectors.reshape(22,63,76),tree_edges=baseline['tree_edges'])
    report.update(initial_npz_sha256=INITIAL_SHA,fixed_baseline_npz_sha256=BASELINE_SHA,
                  target_pair_tensor_sha256=target_sha,
                  tree_edges_sha256=hashlib.sha256(baseline['tree_edges'].tobytes()).hexdigest(),
                  official_math_sha256=hashlib.sha256(Path(dfthc_math.__file__).read_bytes()).hexdigest(),
                  output_body_npz_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),
                  shape=list(initial['W'].shape),word_bits=7,W_fixed=True,max_accepted_steps=max_steps,
                  optimization_cap_seconds=90,setup_seconds=setup,elapsed_seconds=time.perf_counter()-started,
                  proposal_seed=282,sampled_coordinates_per_round=512,max_exact_proposals_per_round=128,
                  two_body_gate_pass=report['final_direct_error2_Ha']<=.02,
                  scope='Two-body quantized angle-grid objective only; no one-body, normalization or score claim',
                  compiler_run=False,native_run=False,full_metrics_run=False)
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in {'steps','rounds'}},indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--max-steps',type=int,default=30)
    args=parser.parse_args();assert 1<=args.max_steps<=30;run(args.max_steps)
