"""Compile an equivalent Chemistry encoding, checking every reused loader."""
import hashlib
import io
import json
from pathlib import Path
import sys
import time
import zipfile

import kickmix as km
import numpy as np


def run(archive,verifier_dir,kit,encoding,output):
    sys.path.insert(0,kit)
    sys.path.insert(0,verifier_dir)
    import builders
    import replay
    from scoreinfra.dfthc_math import reconstruct_u_vectors
    with zipfile.ZipFile(archive) as z:
        original_payload = z.read('dfthcsos/submission.npz')
        original = dict(np.load(io.BytesIO(original_payload)))
        loaders = [z.read(f'dfthcsos/angle_k_{k}.kmb') for k in range(15)]
    payload = Path(encoding).read_bytes()
    p = dict(np.load(io.BytesIO(payload)))
    assert set(p)==set(original)
    for key in p:
        if key!='angle_words': np.testing.assert_array_equal(p[key],original[key])
    words = p['angle_words']
    assert words.shape==(1219,75)
    before = reconstruct_u_vectors(original['angle_words']/64,p['tree_edges'])
    after = reconstruct_u_vectors(words/64,p['tree_edges'])
    signs = np.sign(np.sum(before*after,axis=1))
    np.testing.assert_allclose(before*signs[:,None],after,atol=1e-12)
    root = Path(output)
    assert not root.exists(),'Use a new output directory'
    family = root/'dfthcsos'
    family.mkdir(parents=True)
    (family/'submission.npz').write_bytes(payload)
    domain = replay.Domain(nv=len(words),J=5,brot=7)
    expected = replay.table_batches(words,domain)
    mod = builders.thembones_module(7)
    report = dict(encoding=Path(encoding).stem,npz_sha256=hashlib.sha256(payload).hexdigest(),
                  source_npz_sha256=hashlib.sha256(original_payload).hexdigest(),
                  compiler_sha256=builders.TB_SHA256,seed=0,effort=1,low_bits=4,
                  slots=[],status='running')
    started = time.perf_counter()
    for slot,raw in enumerate(loaders):
        circuit = km.Circuit.from_file(io.BytesIO(raw),format='kmb')
        parent_count = int(circuit.operation_statistics().num_toffoli_like)
        stream = io.BytesIO()
        circuit.to_file(stream,format='kmx')
        ok,reason = replay.check_ops(replay._ops_from_text(stream.getvalue().decode()),expected,slot,domain)
        reused = bool(ok)
        parent_reason = reason
        if not reused:
            st = mod.compile_circuit((words,slot,4,0,1,True))
            circuit = km.Circuit(st['kmx'])
            ok,reason = replay.check_ops(replay._ops_from_text(st['kmx']),expected,slot,domain)
            assert ok,reason
            assert int(circuit.operation_statistics().num_toffoli_like)==st['toffoli']
            stream = io.BytesIO()
            circuit.to_file(stream,format='kmb')
            raw = stream.getvalue()
        assert circuit.num_qubits<=128
        (family/f'angle_k_{slot}.kmb').write_bytes(raw)
        row = dict(slot=slot,reused_parent=reused,parent_replay_reason=str(parent_reason),
                   exact_replay=True,parent_toffoli=parent_count,
                   selected_toffoli=int(circuit.operation_statistics().num_toffoli_like),
                   sha256=hashlib.sha256(raw).hexdigest())
        report['slots'].append(row)
        (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps(row),flush=True)
    parent = sum(r['parent_toffoli'] for r in report['slots'])
    selected = sum(r['selected_toffoli'] for r in report['slots'])
    report.update(status='complete',parent_loader=parent,selected_loader=selected,
                  improves=selected<parent,seconds=time.perf_counter()-started)
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='slots'}),flush=True)


if __name__=='__main__': run(*sys.argv[1:])
