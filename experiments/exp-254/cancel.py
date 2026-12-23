"""Conservative full-unitary cancellation within stable condition regions."""
from collections import Counter
import hashlib
import io
import json
from pathlib import Path
import re
import sys

import kickmix as km


X_TYPES = {'X','CX','CCX'}
DIAGONAL = {'Z','CZ','CCZ','Z_POW'}
SELF_INVERSE = X_TYPES|{'Z','CZ','CCZ','SWAP','CSWAP'}


def descriptor(line):
    tokens = line.split()
    if not tokens or 'if' in tokens: return None
    name = tokens[0]
    if name not in X_TYPES|DIAGONAL|{'SWAP','CSWAP'}: return None
    wires = tuple(int(t[1:]) for t in tokens[1:] if re.fullmatch(r'q\d+',t))
    if name in ('CCX','CSWAP'):
        expected = 3
    elif name in ('CX','CZ','SWAP'):
        expected = 2
    elif name=='CCZ': expected = 3
    else: expected = 1
    assert len(wires)==expected and len(set(wires))==expected
    if name=='CCX': key = name,tuple(sorted(wires[:2])),wires[2]
    elif name=='CSWAP': key = name,wires[0],tuple(sorted(wires[1:]))
    elif name in ('CZ','CCZ','SWAP'): key = name,tuple(sorted(wires))
    else: key = name,wires
    return name,wires,key


def commute(a,b):
    if a is None or b is None: return False
    na,wa,_ = a
    nb,wb,_ = b
    if na in X_TYPES and nb in X_TYPES:
        return wa[-1] not in wb[:-1] and wb[-1] not in wa[:-1]
    if na in DIAGONAL and nb in DIAGONAL: return True
    if na in X_TYPES and nb in DIAGONAL: return wa[-1] not in wb
    if nb in X_TYPES and na in DIAGONAL: return wb[-1] not in wa
    return set(wa).isdisjoint(wb)


def cancel(text,window=256):
    output,descriptions = [],[]
    removed = Counter()
    for line in text.splitlines():
        desc = descriptor(line)
        match = None
        if desc is not None and desc[0] in SELF_INVERSE:
            examined = 0
            for index in range(len(output)-1,-1,-1):
                if output[index] is None: continue
                examined += 1
                prior = descriptions[index]
                if prior is not None and desc[2]==prior[2]:
                    match = index
                    break
                if examined>=window or not commute(desc,prior): break
        if match is not None:
            output[match] = None
            removed[desc[0]] += 2
        else:
            output.append(line)
            descriptions.append(desc)
    return '\n'.join(line for line in output if line is not None)+'\n',dict(removed)


def run(source,output):
    root = Path(output)
    assert not root.exists(),'Use a new output directory'
    root.mkdir(parents=True)
    original = km.Circuit.from_file(source,format='kmb')
    stream = io.BytesIO()
    original.to_file(stream,format='kmx')
    updated,removed = cancel(stream.getvalue().decode())
    circuit = km.Circuit(updated)
    before = int(original.operation_statistics().num_toffoli_like)
    after = int(circuit.operation_statistics().num_toffoli_like)
    assert after==before-sum(removed.get(k,0) for k in ('CCX','CCZ','CSWAP'))
    assert circuit.num_qubits<=original.num_qubits
    circuit.to_file(root/'candidate.kmb',format='kmb')
    report = dict(status='static_rewrite_complete',removed_gates=removed,
                  source_sha256=hashlib.sha256(Path(source).read_bytes()).hexdigest(),
                  candidate_sha256=hashlib.sha256((root/'candidate.kmb').read_bytes()).hexdigest(),
                  parent_static_toffoli=before,candidate_static_toffoli=after,
                  parent_qubits=original.num_qubits,candidate_qubits=circuit.num_qubits,
                  has_toffoli_or_width_improvement=after<before or circuit.num_qubits<original.num_qubits,
                  functional_verification='not yet run')
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report),flush=True)


if __name__=='__main__': run(*sys.argv[1:])
