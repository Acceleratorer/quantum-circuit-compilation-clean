"""Replace reachable Chemistry CCX products by affine functions of live wires."""
import hashlib
import io
import json
from pathlib import Path
import sys
import time
import zipfile

import kickmix as km
import numpy as np


def affine_solution(wires,value,target,full):
    """Return an XOR source mask, with the constant at bit len(wires), or None."""
    assert 0<=target<len(wires)
    basis = {}
    for source,v in [(len(wires),full)]+[(i,v) for i,v in enumerate(wires) if i!=target]:
        mask = 1<<source
        while v:
            pivot = v.bit_length()
            if pivot not in basis:
                basis[pivot] = v,mask
                break
            old,combination = basis[pivot]
            v ^= old
            mask ^= combination
    result = 0
    while value:
        pivot = value.bit_length()
        if pivot not in basis: return None
        old,combination = basis[pivot]
        value ^= old
        result ^= combination
    assert not (result>>target)&1
    return result


def transform(text,slot,batches,domain,replay):
    wires = [0]*128
    wires[:11] = domain.daddr
    for q,value in replay.incoming(batches,slot,domain).items(): wires[q] = value
    output,changes = [],[]
    tested = 0
    for line_number,line in enumerate(text.splitlines()):
        parsed = replay._ops_from_text(line)
        if not parsed:
            output.append(line)
            continue
        assert len(parsed)==1
        name,args,condition = parsed[0]
        if condition is not None:
            assert name in ('Z','CZ','CCZ')
            output.append(line)
            continue
        if name=='CCX':
            a,b,target = args
            product = wires[a]&wires[b]
            solution = affine_solution(wires,product,target,domain.dmask)
            tested += 1
            if solution is not None:
                controls = [i for i in range(128) if (solution>>i)&1]
                constant = bool((solution>>128)&1)
                check = domain.dmask if constant else 0
                for q in controls: check ^= wires[q]
                assert check==product and target not in controls
                replacement = ([f'X q{target}'] if constant else [])
                replacement += [f'CX q{q} q{target}' for q in controls]
                output.extend(replacement)
                changes.append(dict(line=line_number,controls=controls,constant=constant,target=target))
            else: output.append(line)
            wires[target] ^= product
        else:
            output.append(line)
            if name=='CX': wires[args[1]] ^= wires[args[0]]
            elif name=='X': wires[args[0]] ^= domain.dmask
            elif name=='HMR': wires[args[0]] = 0
            else: assert name in ('Z','CZ','CCZ'),name
    return '\n'.join(output)+'\n',dict(tested=tested,substitutions=changes)


def run(archive,kit,verifier_dir,output):
    root = Path(output)
    assert not root.exists(),'Use a new output directory'
    family = root/'dfthcsos'
    family.mkdir(parents=True)
    sys.path.insert(0,kit)
    import replay
    with zipfile.ZipFile(archive) as z:
        payload = z.read('dfthcsos/submission.npz')
        p = dict(np.load(io.BytesIO(payload)))
        originals = [z.read(f'dfthcsos/angle_k_{k}.kmb') for k in range(15)]
    words = p['angle_words']
    assert words.shape==(1219,75)
    (family/'submission.npz').write_bytes(payload)
    domain = replay.Domain(nv=len(words),J=5,brot=7)
    batches = replay.table_batches(words,domain)
    report = dict(source_npz_sha256=hashlib.sha256(payload).hexdigest(),slots=[],status='running')
    for slot,raw in enumerate(originals):
        tick = time.perf_counter()
        original = km.Circuit.from_file(io.BytesIO(raw),format='kmb')
        stream = io.BytesIO()
        original.to_file(stream,format='kmx')
        text = stream.getvalue().decode()
        ok,why = replay.check_ops(replay._ops_from_text(text),batches,slot,domain)
        assert ok,why
        updated,record = transform(text,slot,batches,domain,replay)
        ok,why = replay.check_ops(replay._ops_from_text(updated),batches,slot,domain)
        assert ok,why
        parent_count = int(original.operation_statistics().num_toffoli_like)
        assert parent_count==record['tested']
        if record['substitutions']:
            circuit = km.Circuit(updated)
            count = int(circuit.operation_statistics().num_toffoli_like)
            assert count==parent_count-len(record['substitutions']) and circuit.num_qubits<=128
            circuit.to_file(family/f'angle_k_{slot}.kmb',format='kmb')
        else:
            count = parent_count
            (family/f'angle_k_{slot}.kmb').write_bytes(raw)
        row = dict(slot=slot,parent_toffoli=parent_count,selected_toffoli=count,
                   exact_replay=True,seconds=time.perf_counter()-tick,**record)
        report['slots'].append(row)
        (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps(row),flush=True)
    report.update(status='complete',parent_loader=sum(s['parent_toffoli'] for s in report['slots']),
                  selected_loader=sum(s['selected_toffoli'] for s in report['slots']))
    report['improves'] = report['selected_loader']<report['parent_loader']
    if report['improves']:
        sys.path.insert(0,verifier_dir)
        import verify
        receipt = verify.verify(family)
        (root/'full.json').write_text(json.dumps(receipt,indent=2)+'\n')
        assert receipt['status']=='PASS'
        report['full_verification'] = receipt
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('slots','full_verification')}),flush=True)


if __name__=='__main__': run(*sys.argv[1:])
