"""Price exact Chemistry loader families at alternate word batch sizes."""
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import time
import zipfile

import kickmix as km
import numpy as np


def run(archive,verifier_dir,kit,output):
    root=Path(output)
    assert not root.exists(),'Use a new output directory'
    root.mkdir(parents=True)
    sys.path.insert(0,kit)
    sys.path.insert(0,verifier_dir)
    import builders
    import replay
    import verify
    builders.thembones_module(7)  # Check vendored source hash before loading instances.
    with zipfile.ZipFile(archive) as z:
        raw=z.read('dfthcsos/submission.npz')
        p=dict(np.load(io.BytesIO(raw)))
    words=p['angle_words']
    assert words.shape==(1219,75) and p['W'].shape==(9,127,45)
    metrics=verify.evaluate_words(verify.load_inputs(p),words,p['tree_edges'],7)
    assert verify.passes_accuracy(metrics)
    h=verify.heuristic_costs(76,9,127,45,7)
    baseline=metrics['lambda_eff']*(h['toffoli']+6440)*(h['qubits']+35)
    report=dict(source_npz_sha256=hashlib.sha256(raw).hexdigest(),
                compiler_sha256=builders.TB_SHA256,baseline_cost=baseline,
                baseline_loader=3220,official_angle_qubit_cap=verify.QUBIT_CAP,
                metrics=metrics,variants=[],status='running')
    def save(): (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    for batch,low_bits in ((6,4),(7,4),(8,4),(6,5),(7,5),(8,5)):
        tick=time.perf_counter()
        spec=importlib.util.spec_from_file_location(f'exp256_j{batch}_l{low_bits}',builders.TB_PATH)
        mod=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.BROT,mod.J=7,batch
        slots=(75+batch-1)//batch
        row=dict(batch=batch,low_bits=low_bits,seed=0,effort=1,slots=[],status='running')
        report['variants'].append(row)
        try:
            analyses=[mod.analyze(words,k,low_bits) for k in range(slots)]
            row['capacity']=[dict(slot=k,high_monomials=len(a.hi_list),low_cache_slots=a.slots_low,
                                  clean_carriers=a.n_clean,phases=len(a.excl),infrastructure=a.infra)
                             for k,a in enumerate(analyses)]
        except (ValueError,RuntimeError) as exc:
            row.update(status='capacity_rejected',error=str(exc))
            save();print(json.dumps(row),flush=True)
            continue
        family=root/f'j{batch}_l{low_bits}'
        family.mkdir()
        (family/'submission.npz').write_bytes(raw)
        domain=replay.Domain(nv=len(words),J=batch,brot=7)
        expected=replay.table_batches(words,domain)
        circuits=[]
        for slot in range(slots):
            st=mod.compile_circuit((words,slot,low_bits,0,1,True))
            ok,why=replay.check_ops(replay._ops_from_text(st['kmx']),expected,slot,domain)
            assert ok,why
            circuit=km.Circuit(st['kmx'])
            count=int(circuit.operation_statistics().num_toffoli_like)
            assert count==st['toffoli'] and circuit.num_qubits<=128
            circuit.to_file(family/f'angle_k_{slot}.kmb',format='kmb')
            circuits.append(circuit)
            row['slots'].append(dict(slot=slot,toffoli=count,qubits=circuit.num_qubits,exact_replay=True))
            save()
        loader=sum(s['toffoli'] for s in row['slots'])
        q=h['qubits']+7*batch
        resources=verify.resource_costs(verify.load_inputs(p),circuits,7,2*loader)
        assert resources['qubits']==q and resources['angles_within_cap']
        cost=verify.score_from_metrics(metrics,resources)
        row.update(status='complete',loader=loader,total_qubits=q,projected_cost=cost,
                   resources=resources,improves=cost<baseline,seconds=time.perf_counter()-tick)
        save();print(json.dumps({k:v for k,v in row.items() if k not in ('slots','capacity')}),flush=True)
        if row['improves']:
            receipt=verify.verify(family)
            (family/'full.json').write_text(json.dumps(receipt,indent=2)+'\n')
            assert receipt['status']=='PASS' and receipt['score']<baseline
            row['full_verification']=receipt
            save()
    report['status']='complete'
    save()


if __name__=='__main__':run(*sys.argv[1:])
