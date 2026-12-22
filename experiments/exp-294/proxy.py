"""Bounded exact-rank block-planner proxies around the pinned Chemistry compiler."""
from pathlib import Path
import hashlib
import json
import sys
import time

import numpy as np
from partition import exact_blocks

SOURCE_SHA='06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30'


def main():
    root=Path('tmp/exp294');assert not root.exists();root.mkdir()
    source=Path('tmp/exp258/inputs/submission.npz')
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE_SHA
    with np.load(source) as z:words=z['angle_words']
    assert words.shape==(1219,75)
    sys.path.insert(0,'tmp/exp210_kit/python/bltc')
    import builders,replay
    import kickmix as km
    module=builders.thembones_module(7)
    original=module.make_blocks
    domain=replay.Domain(nv=len(words),J=5,brot=7)
    expected=replay.table_batches(words,domain)
    report=dict(source_npz_sha256=SOURCE_SHA,compiler_sha256=builders.TB_SHA256,
                compiler_credit=builders.TB_CREDIT,settings=dict(brot=7,J=5,low_bits=4,seed=0,effort=1,engine='auto'),
                local_planner_sha256=hashlib.sha256(Path(__file__).with_name('partition.py').read_bytes()).hexdigest(),
                status='running',slots=[])
    started=time.perf_counter()
    for slot,parent in [(0,244),(7,239),(14,199)]:
        for mode in ('original','exact_rank_partition'):
            details=[]
            if mode=='original':module.make_blocks=original
            else:
                module.make_blocks=lambda an,support,outputs:exact_blocks(an,support,outputs,module.Span,details)
            tick=time.perf_counter()
            try:result=module.compile_circuit((words,slot,4,0,1,True))
            finally:module.make_blocks=original
            ok,reason=replay.check_ops(replay._ops_from_text(result['kmx']),expected,slot,domain)
            assert ok,reason
            circuit=km.Circuit(result['kmx'])
            count=int(circuit.operation_statistics().num_toffoli_like)
            assert count==result['toffoli'] and circuit.num_qubits<=128
            path=root/f'slot_{slot}_{mode}.kmx';path.write_text(result['kmx'])
            row=dict(slot=slot,mode=mode,toffoli=count,parent_toffoli=parent,qubits=int(circuit.num_qubits),
                     exact_replay=True,infra=result['infra'],products=result['products'],
                     compiler_log=result['log'],partition_details=details,
                     kmx_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),seconds=time.perf_counter()-tick)
            report['slots'].append(row)
            (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
            print(json.dumps({k:v for k,v in row.items() if k not in ('partition_details','compiler_log')}),flush=True)
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE_SHA
    report.update(status='complete',elapsed_seconds=time.perf_counter()-started,
                  scope='Three-slot matched compiler proxies; feature-score optimum is not a gate optimum or full-family cost. '
                        'Existing parent remains acceptance baseline. Exact forward/reverse phase/scratch replay only; no native run or submission.')
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':main()
