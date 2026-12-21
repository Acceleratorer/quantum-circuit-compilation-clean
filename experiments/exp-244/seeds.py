"""Search public Chemistry loader compiler seeds and retain cheaper slots."""
import hashlib
import io
import json
from pathlib import Path
import sys
import time
import zipfile

import kickmix as km
import numpy as np


def run(archive,kit,output,seeds=(0,1,2,3),effort=4,low_bits=4):
    sys.path.insert(0,kit)
    import builders
    import replay
    root = Path(output)
    family = root/'dfthcsos'
    started = time.perf_counter()
    with zipfile.ZipFile(archive) as z:
        payload = z.read('dfthcsos/submission.npz')
        words = np.load(io.BytesIO(payload))['angle_words']
        originals = [z.read(f'dfthcsos/angle_k_{k}.kmb') for k in range(15)]
    assert words.shape==(1219,75)
    domain = replay.Domain(nv=len(words),J=5,brot=7)
    expected = replay.table_batches(words,domain)
    mod = builders.thembones_module(7)
    settings = dict(source_sha256=builders.TB_SHA256,credit=builders.TB_CREDIT,
                  npz_sha256=hashlib.sha256(payload).hexdigest(),seeds=list(seeds),effort=effort,
                  low_bits=low_bits,batch=5)
    if root.exists():
        report = json.loads((root/'summary.json').read_text())
        for key,value in settings.items(): assert report[key]==value,(key,'checkpoint mismatch')
        assert (family/'submission.npz').read_bytes()==payload
        assert len(report['slots'])<=len(originals)
        for slot,row in enumerate(report['slots']):
            assert row['slot']==slot
            saved = (family/f'angle_k_{slot}.kmb').read_bytes()
            assert hashlib.sha256(saved).hexdigest()==row['sha256']
            assert len(row['trials'])==len(seeds) and all(t['exact_replay'] for t in row['trials'])
        if report['status']=='complete':
            assert len(report['slots'])==len(originals)
            print('already complete; hashes verified',flush=True)
            return report
        assert report['status']=='running'
        report['resumes'] = report.get('resumes',0)+1
        print('resuming after',len(report['slots']),'verified slots',flush=True)
    else:
        family.mkdir(parents=True)
        (family/'submission.npz').write_bytes(payload)
        report = dict(settings,slots=[],status='running',resumes=0)
    for slot,raw in enumerate(originals):
        original = km.Circuit.from_file(io.BytesIO(raw),format='kmb')
        parent_count = int(original.operation_statistics().num_toffoli_like)
        if slot<len(report['slots']):
            assert report['slots'][slot]['parent_toffoli']==parent_count
            continue
        best = parent_count
        best_seed = None
        best_raw = raw
        trials = []
        for seed in seeds:
            tick = time.perf_counter()
            st = mod.compile_circuit((words,slot,int(low_bits),int(seed),int(effort),True))
            ops = replay._ops_from_text(st['kmx'])
            ok,reason = replay.check_ops(ops,expected,slot,domain)
            assert ok,reason
            circuit = km.Circuit(st['kmx'])
            assert circuit.num_qubits<=128
            count = int(circuit.operation_statistics().num_toffoli_like)
            assert count==st['toffoli']
            trial = dict(seed=int(seed),toffoli=count,qubits=circuit.num_qubits,
                         exact_replay=True,seconds=time.perf_counter()-tick)
            trials.append(trial)
            if count<best:
                stream = io.BytesIO()
                circuit.to_file(stream,format='kmb')
                best_raw = stream.getvalue()
                best,best_seed = count,int(seed)
        (family/f'angle_k_{slot}.kmb').write_bytes(best_raw)
        row = dict(slot=slot,parent_toffoli=parent_count,selected_toffoli=best,
                   selected_seed=best_seed,sha256=hashlib.sha256(best_raw).hexdigest(),trials=trials)
        report['slots'].append(row)
        (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps(dict(slot=slot,parent=parent_count,best=best,seed=best_seed)),flush=True)
    report.update(status='complete',parent_loader=sum(s['parent_toffoli'] for s in report['slots']),
                  selected_loader=sum(s['selected_toffoli'] for s in report['slots']),
                  final_session_seconds=time.perf_counter()-started,
                  recorded_trial_seconds=sum(t['seconds'] for s in report['slots'] for t in s['trials']))
    report['improves'] = report['selected_loader']<report['parent_loader']
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='slots'}),flush=True)


if __name__=='__main__':
    run(*sys.argv[1:4],seeds=tuple(map(int,sys.argv[4].split(','))) if len(sys.argv)>4 else (0,1,2,3),
        effort=int(sys.argv[5]) if len(sys.argv)>5 else 4,
        low_bits=int(sys.argv[6]) if len(sys.argv)>6 else 4)
