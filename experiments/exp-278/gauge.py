"""Exact discrete tree gauges for Chemistry angle words and bounded loader proxies."""
from pathlib import Path
import argparse
import hashlib
import json
import sys
import time
import numpy as np

SOURCE_SHA='06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30'


def tree_system(edges):
    signs=[0]*76
    for j,(a,b) in enumerate(edges):
        a,b=int(a),int(b)
        assert signs[b]==0
        signs[a]^=1<<j;signs[b]=signs[a]
    equations=[s^signs[0] for s in signs[1:]]
    rows=list(equations);pivots=[];rank=0
    for col in range(75):
        found=next((i for i in range(rank,len(rows)) if rows[i]>>col&1),None)
        if found is None:continue
        rows[rank],rows[found]=rows[found],rows[rank]
        for i in range(len(rows)):
            if i!=rank and rows[i]>>col&1:rows[i]^=rows[rank]
        pivots.append(col);rank+=1
    free=[c for c in range(75) if c not in pivots]
    basis=[]
    for col in free:
        value=1<<col
        for pivot,row in zip(pivots,rows):
            if row>>col&1:value|=1<<pivot
        assert all((row&value).bit_count()%2==0 for row in equations)
        basis.append(value)
    return signs,equations,pivots,free,basis


def low_codes(words):
    f=((words>>6)^(words>>5))&1
    for row in range(len(words)):
        np.testing.assert_array_equal(f[row],f[row%16])
    return f[:16].copy()


def make_variant(words,sign_masks,free,basis,target):
    original=low_codes(words)
    gauges=[]
    for low in range(16):
        g=0
        for k,col in enumerate(free):
            if original[low,col]^target[low,k]:g^=basis[k]
        assert len({(s&g).bit_count()%2 for s in sign_masks})==1
        gauges.append(g)
    changed=words.copy()
    for row in range(len(words)):
        for col in range(75):
            if gauges[row%16]>>col&1:changed[row,col]^=64
    np.testing.assert_array_equal(changed&~64,words&~64)
    np.testing.assert_array_equal(low_codes(changed)[:,free],target)
    signs=np.array([1-2*((sign_masks[0]&gauges[row%16]).bit_count()%2) for row in range(len(words))])
    return changed,signs,gauges


def run(compile_proxy=False):
    root=Path('tmp/exp278');root.mkdir(parents=True,exist_ok=True)
    previous=json.loads((root/'summary.json').read_text()) if (root/'summary.json').exists() else None
    if previous:assert previous['source_npz_sha256']==SOURCE_SHA
    source=Path('tmp/exp258/inputs/submission.npz')
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE_SHA
    p=dict(np.load(source));words=p['angle_words'];assert words.shape==(1219,75)
    sys.path.insert(0,'tmp/competition_data_refresh/verifiers/dfthcsos')
    from scoreinfra.dfthc_math import reconstruct_u_vectors
    base=reconstruct_u_vectors(words/64,p['tree_edges'])
    masks,equations,pivots,free,basis=tree_system(p['tree_edges'])
    assert len(pivots)==43 and len(free)==32
    codes=low_codes(words)
    monomials=[m for m in range(1,16) if m.bit_count()>=3]
    cycle=[monomials[k%len(monomials)] for k in range(32)]
    shuffled=cycle.copy();np.random.default_rng(278).shuffle(shuffled)
    targets=dict(original=codes[:,free],free_zero=np.zeros((16,32),dtype=np.int64),
                 cycle_high_degree=np.array([[int(low&m==m) for m in cycle] for low in range(16)]),
                 shuffled_high_degree=np.array([[int(low&m==m) for m in shuffled] for low in range(16)]),
                 previous_position=np.column_stack([codes[:,col-5] if col>=5 else np.zeros(16,dtype=int) for col in free]))
    report=dict(source_npz_sha256=SOURCE_SHA,rank=len(pivots),nullity=len(free),
                pivot_columns=pivots,free_columns=free,basis_bitmasks=[str(g) for g in basis],
                sign_masks=[str(s) for s in masks],variants=[],proxy_slots=[0,7,14],
                scope='Exact word-bit6 tree gauges; bounded compiler proxies only; no fit or full metric evaluation')
    for name,target in targets.items():
        new_words,signs,gauges=make_variant(words,masks,free,basis,target)
        reconstructed=reconstruct_u_vectors(new_words/64,p['tree_edges'])
        error=float(np.max(np.abs(reconstructed-base*signs[:,None])))
        assert error<1e-12,(name,error)
        candidate=dict(p);candidate['angle_words']=new_words
        candidate['U']=p['U']*signs[76:].reshape(9,127,1)
        for key in ('W','H2_I','Hsym_lower','H1_I','tree_edges'):
            np.testing.assert_array_equal(candidate[key],p[key])
        path=root/f'{name}.npz'
        if path.exists():
            with np.load(path) as existing:
                for key in candidate:np.testing.assert_array_equal(existing[key],candidate[key])
        else:np.savez(path,**candidate)
        row=dict(name=name,npz_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                 vector_max_abs_error_after_sign=error,changed_words=int(np.count_nonzero(new_words!=words)),
                 gauge_by_low_address=[str(g) for g in gauges],row_global_signs=signs.tolist(),
                 target_free_monomials=cycle if name=='cycle_high_degree' else shuffled if name=='shuffled_high_degree' else None,
                 invariance_pass=True,proxies=[])
        report['variants'].append(row)
        if previous:
            old=next((r for r in previous['variants'] if r['name']==name),None)
            if old:
                assert old['npz_sha256']==row['npz_sha256']
                row['proxies']=old['proxies']
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(f'PASS invariance:{len(targets)} variants,1219 rows each,rank43/nullity32',flush=True)
    if not compile_proxy:return
    import kickmix as km
    sys.path.insert(0,'tmp/exp210_kit/python/bltc')
    import builders,replay
    module=builders.thembones_module(7)
    report.update(compiler_sha256=builders.TB_SHA256,compiler_credit=builders.TB_CREDIT,
                  settings=dict(brot=7,J=5,low_bits=4,seed=0,effort=1),status='compiling_proxies')
    if previous:
        assert previous['compiler_sha256']==report['compiler_sha256']
        assert previous['settings']==report['settings']
    for row in report['variants']:
        new_words=np.load(root/f"{row['name']}.npz")['angle_words']
        domain=replay.Domain(nv=len(new_words),J=5,brot=7)
        expected=replay.table_batches(new_words,domain)
        for slot,parent in zip((0,7,14),(244,239,199)):
            done=next((t for t in row['proxies'] if t['slot']==slot),None)
            if done:
                assert done['exact_replay'] and done['parent_toffoli']==parent
                assert hashlib.sha256((root/f"{row['name']}_slot{slot}.kmx").read_bytes()).hexdigest()==done['kmx_sha256']
                continue
            before=time.perf_counter()
            st=module.compile_circuit((new_words,slot,4,0,1,True))
            ok,reason=replay.check_ops(replay._ops_from_text(st['kmx']),expected,slot,domain)
            assert ok,reason
            circuit=km.Circuit(st['kmx']);count=int(circuit.operation_statistics().num_toffoli_like)
            assert circuit.num_qubits<=128 and count==st['toffoli']
            kmx=root/f"{row['name']}_slot{slot}.kmx";kmx.write_text(st['kmx'])
            trial=dict(slot=slot,toffoli=count,qubits=int(circuit.num_qubits),parent_toffoli=parent,
                       exact_replay=True,kmx_sha256=hashlib.sha256(kmx.read_bytes()).hexdigest(),
                       elapsed_seconds=time.perf_counter()-before)
            row['proxies'].append(trial)
            (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
            print(row['name'],trial,flush=True)
        row['proxy_total']=sum(t['toffoli'] for t in row['proxies'])
    report.update(status='complete',parent_proxy_total=682,
                  best_proxy_variant=min(report['variants'],key=lambda r:r['proxy_total'])['name'],
                  limitation='Proxy ranking only: every gauge changes all15 loader slots; no full-family cost or accuracy claim')
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--compile-proxy',action='store_true')
    run(parser.parse_args().compile_proxy)
