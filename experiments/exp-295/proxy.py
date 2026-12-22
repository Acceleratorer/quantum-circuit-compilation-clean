"""Canonical mixed-output basis proxies for unchanged Chemistry words."""
from pathlib import Path
import hashlib
import json
import sys
import time

import numpy as np
from basis import canonicalize

SOURCE_SHA='06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30'


def main():
    root=Path('tmp/exp295');assert not root.exists();root.mkdir()
    source=Path('tmp/exp258/inputs/submission.npz')
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE_SHA
    with np.load(source) as z:words=z['angle_words']
    prior=json.loads(Path('tmp/exp294/summary.json').read_text())
    assert prior['status']=='complete' and prior['source_npz_sha256']==SOURCE_SHA
    sys.path.insert(0,'tmp/exp210_kit/python/bltc')
    import builders,replay
    import kickmix as km
    mod=builders.thembones_module(7);original=mod.analyze
    assert prior['compiler_sha256']==builders.TB_SHA256
    domain=replay.Domain(nv=len(words),J=5,brot=7);expected=replay.table_batches(words,domain)
    report=dict(source_npz_sha256=SOURCE_SHA,compiler_sha256=builders.TB_SHA256,compiler_credit=builders.TB_CREDIT,
                local_basis_sha256=hashlib.sha256(Path(__file__).with_name('basis.py').read_bytes()).hexdigest(),
                settings=prior['settings'],status='running',slots=[])
    started=time.perf_counter()
    for slot in (0,7,14):
        control=next(r for r in prior['slots'] if r['slot']==slot and r['mode']=='original')
        assert control['exact_replay']
        assert hashlib.sha256(Path(f'tmp/exp294/slot_{slot}_original.kmx').read_bytes()).hexdigest()==control['kmx_sha256']
        details=[]
        def analyze(*args,**kwargs):
            an=original(*args,**kwargs)
            details.append(canonicalize(an))
            return an
        mod.analyze=analyze;tick=time.perf_counter()
        try:result=mod.compile_circuit((words,slot,4,0,1,True))
        finally:mod.analyze=original
        ok,reason=replay.check_ops(replay._ops_from_text(result['kmx']),expected,slot,domain)
        assert ok,reason
        circuit=km.Circuit(result['kmx']);count=int(circuit.operation_statistics().num_toffoli_like)
        assert count==result['toffoli'] and circuit.num_qubits<=128
        path=root/f'slot_{slot}.kmx';path.write_text(result['kmx'])
        row=dict(slot=slot,toffoli=count,original_rebuild_toffoli=control['toffoli'],parent_toffoli=control['parent_toffoli'],
                 qubits=int(circuit.num_qubits),exact_replay=True,basis_checks=details,
                 infra=result['infra'],products=result['products'],compiler_log=result['log'],
                 kmx_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),seconds=time.perf_counter()-tick)
        report['slots'].append(row)
        (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps({k:v for k,v in row.items() if k not in ('basis_checks','compiler_log')}),flush=True)
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE_SHA
    report.update(status='complete',elapsed_seconds=time.perf_counter()-started,
                  scope='Three compiler proxies on unchanged physical words; exact mixed-map and forward/reverse phase/scratch checks. '
                        'No full-family or native cost claim, archive or submission.')
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':main()
