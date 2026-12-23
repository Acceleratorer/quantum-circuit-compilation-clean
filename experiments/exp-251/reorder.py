"""Reorder Chemistry leaves together with weights and price exact loaders."""
import hashlib
import io
import json
from pathlib import Path
import sys
import time
import zipfile

import kickmix as km
import numpy as np


def reorder(params, order):
    r,b,_ = params['W'].shape
    n = params['U'].shape[-1]
    order = np.asarray(order)
    assert order.shape==(r,b)
    np.testing.assert_array_equal(np.sort(order,axis=1),np.tile(np.arange(b),(r,1)))
    rows = np.arange(r)[:,None]
    words = params['angle_words']
    assert words.shape==(n+r*b,n-1)
    return dict(params,U=params['U'][rows,order],W=params['W'][rows,order],
                angle_words=np.concatenate([words[:n],words[n:].reshape(r,b,n-1)[rows,order].reshape(-1,n-1)]))


def orders(words,r,b,n):
    body = words[n:].reshape(r,b,n-1)
    identity = np.tile(np.arange(b),(r,1))
    yield 'identity',identity
    yield 'reverse',identity[:,::-1]
    for shift in (1,16,64):
        yield f'roll_{shift}',np.roll(identity,shift,axis=1)
    for start in (0,5,25,50):
        yield f'lex_{start}',np.array([np.lexsort(np.roll(g,-start,axis=1).T[::-1]) for g in body])
    lookup = np.array([i.bit_count() for i in range(256)],dtype=np.uint8)
    for start_rule in ('first','lightest'):
        groups = []
        for group in body:
            distance = lookup[group[:,None,:]^group[None,:,:]].sum(axis=-1)
            current = 0 if start_rule=='first' else int(np.argmin(lookup[group].sum(axis=1)))
            remaining = np.ones(b,dtype=bool)
            path = []
            for _ in range(b):
                path.append(current)
                remaining[current] = False
                current = int(np.argmin(np.where(remaining,distance[current],10**9)))
            groups.append(path)
        yield f'hamming_{start_rule}',np.asarray(groups)
    rng = np.random.default_rng(251)
    yield 'random_control',np.array([rng.permutation(b) for _ in range(r)])


def run(archive,verifier_dir,kit,output):
    sys.path.insert(0,verifier_dir)
    sys.path.insert(0,kit)
    import verify
    import builders
    import replay
    root = Path(output)
    assert not root.exists(),'Use a new output directory'
    root.mkdir(parents=True)
    with zipfile.ZipFile(archive) as z:
        raw = z.read('dfthcsos/submission.npz')
        p = dict(np.load(io.BytesIO(raw)))
    assert p['W'].shape==(9,127,45)
    words = p['angle_words']
    before = verify.evaluate_words(verify.load_inputs(p),words,p['tree_edges'],7)
    baseline = before['lambda_eff']*12862*405
    mod = builders.thembones_module(7)
    domain = replay.Domain(nv=len(words),J=5,brot=7)
    report = dict(source_npz_sha256=hashlib.sha256(raw).hexdigest(),
                  compiler_sha256=builders.TB_SHA256,baseline_metrics=before,
                  baseline_cost=baseline,baseline_loader=3220,seed=0,effort=1,low_bits=4,
                  proxy_slots=[0,7,14],variants=[],status='running')
    candidates,compiled = {},{}

    def save(): (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')

    def compile_slot(name,params,slot):
        key = name,slot
        if key in compiled: return compiled[key]
        st = mod.compile_circuit((params['angle_words'],slot,4,0,1,True))
        expected = replay.table_batches(params['angle_words'],domain)
        ok,reason = replay.check_ops(replay._ops_from_text(st['kmx']),expected,slot,domain)
        assert ok,reason
        circuit = km.Circuit(st['kmx'])
        count = int(circuit.operation_statistics().num_toffoli_like)
        assert count==st['toffoli'] and circuit.num_qubits<=128
        family = root/name
        family.mkdir(exist_ok=True)
        circuit.to_file(family/f'angle_k_{slot}.kmb',format='kmb')
        entry = dict(slot=slot,toffoli=count,qubits=circuit.num_qubits,exact_replay=True)
        compiled[key] = entry
        return entry

    for name,order in orders(words,9,127,76):
        tick = time.perf_counter()
        params = reorder(p,order)
        candidates[name] = params
        np.savez(root/f'{name}.npz',**params)
        row = dict(name=name,order_sha256=hashlib.sha256(order.astype('<i8').tobytes()).hexdigest(),
                   slots=[],status='proxy')
        report['variants'].append(row)
        for slot in report['proxy_slots']:
            row['slots'].append(compile_slot(name,params,slot))
        row.update(proxy_total=sum(s['toffoli'] for s in row['slots']),seconds=time.perf_counter()-tick)
        save()
        print(json.dumps({k:v for k,v in row.items() if k not in ('order','slots')}),flush=True)

    # The proxy selects candidates; only a complete family can justify improvement.
    selected = sorted(report['variants'],key=lambda r:r['proxy_total'])[:2]
    for row in selected:
        name = row['name']
        params = candidates[name]
        metrics = verify.evaluate_words(verify.load_inputs(params),params['angle_words'],params['tree_edges'],7)
        for key in ('error_1','error_2','lambda_eff','E_gap'):
            np.testing.assert_allclose(metrics[key],before[key],atol=1e-9,rtol=1e-9)
        assert verify.passes_accuracy(metrics)
        row['metrics'] = metrics
        row['slots'] = [compile_slot(name,params,k) for k in range(15)]
        family = root/name
        np.savez(family/'submission.npz',**params)
        loader = sum(s['toffoli'] for s in row['slots'])
        cost = metrics['lambda_eff']*(6422+2*loader)*405
        row.update(status='complete',loader=loader,projected_cost=cost,improves=cost<baseline)
        if row['improves']:
            receipt = verify.verify(family)
            (family/'full.json').write_text(json.dumps(receipt,indent=2)+'\n')
            assert receipt['status']=='PASS' and receipt['score']<baseline
            row['full_verification'] = receipt
        save()
        print(json.dumps({k:v for k,v in row.items() if k not in ('order','slots','full_verification')}),flush=True)
    report['status'] = 'complete'
    save()


if __name__=='__main__': run(*sys.argv[1:])
