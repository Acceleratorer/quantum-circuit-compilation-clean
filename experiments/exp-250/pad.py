"""Add one zero-weight Chemistry leaf per group and price actual loader families."""
import io
import json
from pathlib import Path
import sys
import time
import zipfile

import kickmix as km
import numpy as np


def padded(params,mode):
    assert mode in ('zero','first','last')
    r,b,c = params['W'].shape
    n = params['U'].shape[-1]
    words = params['angle_words']
    assert words.shape==(n+r*b,n-1)
    body = words[n:].reshape(r,b,n-1)
    if mode=='zero':
        extra_words = np.zeros((r,1,n-1),dtype=words.dtype)
        extra_u = np.zeros((r,1,n),dtype=params['U'].dtype)
        extra_u[:,:,0] = 1
    else:
        index = 0 if mode=='first' else b-1
        extra_words = body[:,index:index+1]
        extra_u = params['U'][:,index:index+1]
    return dict(params,U=np.concatenate([params['U'],extra_u],axis=1),
                W=np.concatenate([params['W'],np.zeros((r,1,c),dtype=params['W'].dtype)],axis=1),
                angle_words=np.concatenate([words[:n],np.concatenate([body,extra_words],axis=1).reshape(-1,n-1)]))


def run(archive,verifier_dir,kit,output):
    sys.path.insert(0,verifier_dir)
    sys.path.insert(0,kit)
    import verify
    import builders
    import replay
    with zipfile.ZipFile(archive) as z:
        p = dict(np.load(io.BytesIO(z.read('dfthcsos/submission.npz'))))
    assert p['W'].shape==(9,127,45)
    before = verify.evaluate_words(verify.load_inputs(p),p['angle_words'],p['tree_edges'],7)
    baseline = before['lambda_eff']*12862*405
    root = Path(output)
    assert not root.exists(),'Use a new output directory'
    root.mkdir(parents=True)
    mod = builders.thembones_module(7)
    report = dict(baseline_metrics=before,baseline_cost=baseline,baseline_loader=3220,
                  compiler_sha256=builders.TB_SHA256,seed=0,effort=1,low_bits=4,variants=[])
    for mode in ('zero','first','last'):
        started = time.perf_counter()
        candidate = padded(p,mode)
        words = candidate['angle_words']
        metrics = verify.evaluate_words(verify.load_inputs(candidate),words,p['tree_edges'],7)
        for key in ('error_1','error_2','lambda_eff','E_gap'):
            np.testing.assert_allclose(metrics[key],before[key],atol=1e-9,rtol=1e-9)
        assert verify.passes_accuracy(metrics)
        family = root/mode
        family.mkdir()
        np.savez(family/'submission.npz',**candidate)
        domain = replay.Domain(nv=len(words),J=5,brot=7)
        expected = replay.table_batches(words,domain)
        row = dict(mode=mode,shape=[9,128,45],rows=len(words),metrics=metrics,slots=[],status='running')
        report['variants'].append(row)
        for slot in range(15):
            st = mod.compile_circuit((words,slot,4,0,1,True))
            ok,reason = replay.check_ops(replay._ops_from_text(st['kmx']),expected,slot,domain)
            assert ok,reason
            circuit = km.Circuit(st['kmx'])
            assert circuit.num_qubits<=128
            count = int(circuit.operation_statistics().num_toffoli_like)
            assert count==st['toffoli']
            circuit.to_file(family/f'angle_k_{slot}.kmb',format='kmb')
            row['slots'].append(dict(slot=slot,toffoli=count,qubits=circuit.num_qubits,exact_replay=True))
        loader = sum(s['toffoli'] for s in row['slots'])
        h = verify.heuristic_costs(76,9,128,45,7)
        cost = metrics['lambda_eff']*(h['toffoli']+2*loader)*(h['qubits']+35)
        row.update(status='complete',loader=loader,heuristic_toffoli=h['toffoli'],qubits=h['qubits']+35,
                   projected_cost=cost,improves=cost<baseline,seconds=time.perf_counter()-started)
        if row['improves']:
            receipt = verify.verify(family)
            (family/'full.json').write_text(json.dumps(receipt,indent=2)+'\n')
            assert receipt['status']=='PASS' and receipt['score']<baseline
            row['full_verification'] = receipt
        (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps({k:v for k,v in row.items() if k not in ('slots','full_verification')}),flush=True)
    return report


if __name__=='__main__': run(*sys.argv[1:])
