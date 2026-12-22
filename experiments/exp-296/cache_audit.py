"""Exact-data cache lifetime census for the retained Chemistry loaders."""
from collections import Counter
from pathlib import Path
import hashlib
import io
import json
import sys
import zipfile

import numpy as np

SOURCE_SHA='06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30'


def classify(value,n,low_bits):
    rows=np.unpackbits(np.frombuffer(value.to_bytes((2*n+7)//8,'little'),dtype=np.uint8),bitorder='little')[:2*n].reshape(2,n)
    if not np.array_equal(rows[0],rows[1]):return 'pass_dependent'
    width=1<<low_bits
    if np.array_equal(rows[0],rows[0,:width][np.arange(n)%width]):return 'low_only'
    if all(np.all(rows[0,j:min(j+width,n)]==rows[0,j]) for j in range(0,n,width)):return 'high_only'
    return 'mixed'


def main():
    root=Path('tmp/exp296');assert not root.exists();root.mkdir()
    source=Path('tmp/exp258/inputs/submission.npz')
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE_SHA
    with np.load(source) as z:words=z['angle_words']
    sys.path.insert(0,'tmp/exp210_kit/python/bltc')
    import replay
    import kickmix as km
    domain=replay.Domain(nv=len(words),J=5,brot=7);batches=replay.table_batches(words,domain)
    report=dict(source_npz_sha256=SOURCE_SHA,status='running',slots=[],
                scope='Census of existing valid Chemistry circuits, not a generated improvement. '
                      'Data classifications cover both passes; independent replay covers phase/scratch. '
                      'No compiler cap is lifted and no other circuit family is inspected.')
    with zipfile.ZipFile('tmp/exp279/submission.zip') as archive:
        for slot in (0,7,14):
            raw=archive.read(f'dfthcsos/angle_k_{slot}.kmb')
            circuit=km.Circuit.from_file(io.BytesIO(raw),format='kmb')
            buf=io.BytesIO();circuit.to_file(buf,format='kmx')
            ops=replay._ops_from_text(buf.getvalue().decode())
            ok,reason=replay.check_ops(ops,batches,slot,domain);assert ok,reason
            summaries=[]
            for low_bits in (3,4):
                wires=[0]*128;wires[:11]=domain.daddr
                for q,v in replay.incoming(batches,slot,domain).items():wires[q]=v
                counts=Counter();live={};lifetimes=[];allocations=Counter();peak=Counter()
                high_started=0;first_exceeds_scratch=None;hints=[]
                for index,(name,args,condition) in enumerate(ops):
                    if condition is not None:
                        assert name in ('Z','CZ','CCZ');continue
                    if name=='CX':a,t=args;wires[t]^=wires[a]
                    elif name=='X':wires[args[0]]^=domain.dmask
                    elif name=='CCX':
                        a,b,t=args;product=wires[a]&wires[b]
                        kind=classify(product,len(words),low_bits);counts[kind]+=1
                        if wires[t]==0 and t not in live:
                            live[t]=dict(start=index,wire=t,kind=kind,target_is_scratch=t>=46)
                            allocations[kind]+=1
                            if kind=='high_only':
                                high_started+=1
                                if high_started>82 and first_exceeds_scratch is None:
                                    first_exceeds_scratch=index
                        wires[t]^=product
                    elif name=='HMR':
                        t=args[0]
                        if t in live:
                            record=live.pop(t);lifetimes.append(dict(record,end=index))
                        wires[t]=0
                    else:assert name in ('Z','CZ','CCZ'),name
                    active=Counter(v['kind'] for v in live.values())
                    peak['all']=max(peak['all'],len(live))
                    for kind,count in active.items():peak[kind]=max(peak[kind],count)
                for q,v in enumerate(wires):
                    if q<11:expected=domain.daddr[q]
                    elif q<46:expected=batches[slot+1][q]|(batches[slot][q]<<len(words))
                    else:expected=0
                    assert v==expected,(slot,q)
                assert not live, 'Every tracked fresh zero-target AND must be erased by HMR'
                summaries.append(dict(low_bits=low_bits,ccx_classes=dict(counts),
                                      fresh_zero_target_and_allocations=dict(allocations),
                                      peak_simultaneous_tracked_and=dict(peak),
                                      completed_lifetimes=len(lifetimes),
                                      cumulative_high_allocations_exceed_82_at_op=first_exceeds_scratch,
                                      high_lifetime_samples=[v for v in lifetimes if v['kind']=='high_only'][:8]))
            row=dict(slot=slot,circuit_sha256=hashlib.sha256(raw).hexdigest(),qubits=int(circuit.num_qubits),
                     toffoli=int(circuit.operation_statistics().num_toffoli_like),exact_replay=True,classifications=summaries)
            assert row['qubits']<=128
            report['slots'].append(row)
            (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
            print(json.dumps(row),flush=True)
    report['status']='complete'
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':main()
