"""Audit grouped initialization compatibility and profile Chemistry loader capacity."""
import io
import json
import math
from pathlib import Path
import sys
import zipfile

import kickmix as km
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-236'))
from train import initialize
from continuous import Model


def run(archive,verifier_dir,kit,grouped,old_grouped,old_quantized,output):
    sys.path.insert(0,kit)
    sys.path.insert(0,verifier_dir)
    import verify
    import builders
    import replay
    root = Path(output)
    assert not root.exists(),'Use a new output directory'
    root.mkdir(parents=True)
    checks = []
    for name,path in [('legacy_22',old_grouped),('new_18',grouped)]:
        _,body,u,w,target,expected = initialize(archive,verifier_dir,path)
        model = Model(target,76,w.shape,float(np.sqrt(np.mean(w*w))))
        actual = model.direct_error(model.pack(u,w))
        np.testing.assert_allclose(actual,expected,atol=1e-9)
        checks.append(dict(name=name,shape=list(w.shape),expected_error=expected,direct_error=actual))
    with zipfile.ZipFile(archive) as z:
        original = dict(np.load(io.BytesIO(z.read('dfthcsos/submission.npz'))))
    with np.load(grouped) as data: groups = data['groups'].copy()
    source_words = original['angle_words']
    selected = source_words[76:][groups]
    order = np.argsort(groups,axis=1)
    sorted_words = selected[np.arange(len(groups))[:,None],order]
    sorted_u = u[np.arange(len(groups))[:,None],order]
    sorted_w = w[np.arange(len(groups))[:,None],order]
    np.testing.assert_allclose(model.direct_error(model.pack(sorted_u,sorted_w)),actual,atol=1e-9)
    tables = []
    for name,table,weights in [('score_order',selected,w),('source_order',sorted_words,sorted_w)]:
        words = np.concatenate([source_words[:76],table.reshape(-1,75)])
        np.savez(root/f'{name}.npz',angle_words=words,W=weights,error_2=actual)
        tables.append((name,words,True))
    with np.load(old_quantized) as data:
        prior_words = np.concatenate([source_words[:76],data['angle_words']])
    tables.append(('trained_22',prior_words,False))
    mod = builders.thembones_module(7)
    capacity = []
    for name,words,compile_first in tables:
        row = dict(name=name,rows=len(words),splits=[])
        for low_bits in (4,5):
            try:
                an = mod.analyze(words,0,low_bits)
                entry = dict(low_bits=low_bits,fits=True,infrastructure=an.infra,
                             mixed_columns=int(an.X0.shape[1]))
            except (ValueError,RuntimeError) as exc:
                entry = dict(low_bits=low_bits,fits=False,error=str(exc))
            row['splits'].append(entry)
        if compile_first and row['splits'][0]['fits']:
            st = mod.compile_circuit((words,0,4,0,1,True))
            expected_words = replay.table_batches(words,replay.Domain(nv=len(words),J=5,brot=7))
            ok,reason = replay.check_ops(replay._ops_from_text(st['kmx']),expected_words,0,
                                       replay.Domain(nv=len(words),J=5,brot=7))
            assert ok,reason
            circuit = km.Circuit(st['kmx'])
            assert int(circuit.operation_statistics().num_toffoli_like)==st['toffoli']
            assert circuit.num_qubits<=128
            row['first_slot'] = dict(toffoli=int(st['toffoli']),qubits=circuit.num_qubits,exact_replay=True)
        capacity.append(row)
    prices = []
    lam,baseline,score,leader = 46.86214096693458,244110047.1322686,33.64876,36.97325
    for r,b,c in [(9,127,45),(22,63,19),(18,63,23),(17,63,24),(16,63,26),(20,63,21)]:
        h = verify.heuristic_costs(76,r,b,c,7)
        q = h['qubits']+35
        cost = lam*(h['toffoli']+6440)*q
        target = baseline*(score/leader)**3
        prices.append(dict(shape=[r,b,c],rows=76+r*b,qubits=q,heuristic_toffoli=h['toffoli'],
                           conditional_score_at_loader_3220=score*(baseline/cost)**(1/3),
                           max_loader_to_beat_recorded_leader=math.ceil((target/(lam*q)-h['toffoli'])/2)-1))
    result = dict(initialization_checks=checks,within_group_sort_preserves_error=True,
                  compiler_sha256=builders.TB_SHA256,capacity=capacity,conditional_prices=prices,
                  assumed_lambda=lam,baseline_score=score,recorded_leader_score=leader)
    (root/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2),flush=True)


if __name__=='__main__': run(*sys.argv[1:])
