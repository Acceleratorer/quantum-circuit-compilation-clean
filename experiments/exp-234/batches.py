"""Compile and exactly replay chemistry families with different batch sizes."""
import io
import json
from pathlib import Path
import sys
import zipfile
import time
import math
import numpy as np
import kickmix as km


def run(archive,kit,output,batch_sizes=(4,5,6,7),low_bits=4):
    sys.path.insert(0,kit)
    import builders
    import replay
    from rank import SlotRanks
    with zipfile.ZipFile(archive) as z:
        words = np.load(io.BytesIO(z.read('dfthcsos/submission.npz')))['angle_words']
    mod = builders.thembones_module(7)
    dest = Path(output)
    dest.mkdir(parents=True,exist_ok=True)
    records = []
    for batch in batch_sizes:
        mod.J = batch
        domain = replay.Domain(nv=len(words),J=batch,brot=7)
        expected = replay.table_batches(words,domain)
        ranks = SlotRanks(words,J=batch).slot_ranks()
        qtotal = 405+7*(batch-5)
        budget = math.ceil((12862*405/qtotal-6422)/2)-1
        report = dict(batch=batch,mixed_ranks=ranks,sum_ranks=sum(ranks),
                      qubits=qtotal,improving_loader_budget=budget,slots=[],
                      source_sha256=builders.TB_SHA256,seed=0,effort=1,low_bits=low_bits)
        family = dest/f'J{batch}'
        family.mkdir(exist_ok=True)
        started = time.perf_counter()
        try:
            for k in range(len(ranks)):
                st = mod.compile_circuit((words,k,low_bits,0,1,True))
                ops = replay._ops_from_text(st['kmx'])
                ok,reason = replay.check_ops(ops,expected,k,domain)
                assert ok,reason
                c = km.Circuit(st['kmx'])
                assert c.num_qubits<=128
                native = int(c.operation_statistics().num_toffoli_like)
                assert native==st['toffoli']
                c.to_file(family/f'angle_k_{k}.kmb',format='kmb')
                report['slots'].append(dict(slot=k,toffoli=native,qubits=c.num_qubits,replay=True))
            total = sum(r['toffoli'] for r in report['slots'])
            report.update(status='complete',loader_per_pass=total,
                          cost_ratio=(6422+2*total)*qtotal/(12862*405),
                          chemistry_only_projection=33.64876*((12862*405)/((6422+2*total)*qtotal))**(1/3))
        except Exception as exc:
            report.update(status='failed',error=f'{type(exc).__name__}: {exc}')
        report['seconds'] = time.perf_counter()-started
        records.append(report)
        (dest/'summary.json').write_text(json.dumps(records,indent=2))
        print(json.dumps({k:v for k,v in report.items() if k not in ('slots','mixed_ranks')}),flush=True)
    return records


if __name__=='__main__':
    run(*sys.argv[1:4],batch_sizes=tuple(map(int,sys.argv[4].split(','))) if len(sys.argv)>4 else (4,5,6,7),
        low_bits=int(sys.argv[5]) if len(sys.argv)>5 else 4)
