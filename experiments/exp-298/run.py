"""Bounded source-cache-aware Chemistry window search, with full exact replay."""
from pathlib import Path
import hashlib
import io
import json
import sys
import time
import zipfile

import numpy as np
from window import apply,segments,solve

SOURCE_SHA='06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30'


def text_op(op):
    name,args,condition=op
    text=name+' '+' '.join('q'+str(a) if isinstance(a,int) else a for a in args)
    return text+(' if '+condition if condition is not None else '')


def main(output='tmp/exp298',search=solve,extra_settings=None):
    root=Path(output);assert not root.exists();root.mkdir()
    source=Path('tmp/exp258/inputs/submission.npz')
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE_SHA
    with np.load(source) as z:words=z['angle_words']
    sys.path.insert(0,'tmp/exp210_kit/python/bltc')
    import builders,replay
    import kickmix as km
    Span=builders.thembones_module(7).Span
    prior=json.loads(Path('tmp/exp296/summary.json').read_text())
    assert prior['status']=='complete' and prior['source_npz_sha256']==SOURCE_SHA
    domain=replay.Domain(nv=len(words),J=5,brot=7);batches=replay.table_batches(words,domain)
    report=dict(source_npz_sha256=SOURCE_SHA,compiler_span_source_sha256=builders.TB_SHA256,
                helper_sha256=hashlib.sha256(Path(__file__).with_name('window.py').read_bytes()).hexdigest(),
                settings=dict(slots=[0,7,14],max_windows_per_slot=3,max_signals=192,max_pairs=20000,seconds_per_search=12),
                status='running',slots=[])
    if extra_settings is not None:report['search_override']=extra_settings
    started=time.perf_counter()
    with zipfile.ZipFile('tmp/exp279/submission.zip') as archive:
        for slot in (0,7,14):
            raw=archive.read(f'dfthcsos/angle_k_{slot}.kmb')
            old_row=next(r for r in prior['slots'] if r['slot']==slot)
            assert hashlib.sha256(raw).hexdigest()==old_row['circuit_sha256']
            circuit=km.Circuit.from_file(io.BytesIO(raw),format='kmb')
            buf=io.BytesIO();circuit.to_file(buf,format='kmx');original_text=buf.getvalue().decode()
            ops=replay._ops_from_text(original_text)
            ok,reason=replay.check_ops(ops,batches,slot,domain);assert ok,reason
            ranges=list(segments(ops))
            ranked=sorted(ranges,key=lambda p:-sum(op[0]=='CCX' and op[1][2] in domain.wordq for op in ops[p[0]:p[1]]))[:3]
            selected=set(ranked);states={};state=[0]*128;state[:11]=domain.daddr
            for q,v in replay.incoming(batches,slot,domain).items():state[q]=v
            starts={a for a,b in selected}
            for i,op in enumerate(ops):
                if i in starts:states[i]=state.copy()
                if op[2] is not None:continue
                if op[0] in ('X','CX','CCX'):apply(state,op,domain.dmask)
                elif op[0]=='HMR':state[op[1][0]]=0
                else:assert op[0] in ('Z','CZ','CCZ')
            changes=[];windows=[]
            for a,b in ranked:
                replacement,record=search(ops[a:b],states[a],set(domain.wordq),domain.dmask,Span)
                record.update(start_op=a,end_op=b)
                windows.append(record)
                if replacement is not None:changes.append((a,b,replacement))
                print(json.dumps(dict(slot=slot,**record)),flush=True)
            new_ops=ops.copy()
            for a,b,replacement in sorted(changes,reverse=True):new_ops[a:b]=replacement
            ok,reason=replay.check_ops(new_ops,batches,slot,domain);assert ok,reason
            header=[line for line in original_text.splitlines() if line.startswith(('APPEND_TO_REGISTER','REGISTER'))]
            new_text='\n'.join(header+[text_op(op) for op in new_ops])+'\n'
            candidate=km.Circuit(new_text)
            count=int(candidate.operation_statistics().num_toffoli_like)
            old_count=int(circuit.operation_statistics().num_toffoli_like)
            assert count==old_count-sum(r.get('saved_ccx',0) for r in windows) and candidate.num_qubits<=128
            row=dict(slot=slot,parent_sha256=old_row['circuit_sha256'],parent_toffoli=old_count,
                     candidate_toffoli=count,saved=old_count-count,exact_replay=True,
                     qubits=int(candidate.num_qubits),windows=windows)
            if count<old_count:
                target=root/f'angle_k_{slot}.kmb';candidate.to_file(target,format='kmb')
                row['candidate_kmb_sha256']=hashlib.sha256(target.read_bytes()).hexdigest()
            report['slots'].append(row)
            (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE_SHA
    report.update(status='complete',elapsed_seconds=time.perf_counter()-started,
                  scope='Three largest phase-free windows per selected slot. Fixed unchanged end-state controls and target-minimal independent product bases only. '
                        'Rank skips do not exclude mutable-control or other nonlinear circuits. Full symbolic replay, no native verifier or submission yet.')
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':main(sys.argv[1] if len(sys.argv)>1 else 'tmp/exp298')
