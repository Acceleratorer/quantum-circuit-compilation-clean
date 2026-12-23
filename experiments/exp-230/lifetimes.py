"""Reuse InvSqrt scratch wires after unconditional measurement and reset."""
import hashlib
import heapq
import io
import json
from pathlib import Path
import re
import sys
import zipfile
import kickmix as km


def read(path):
    path = Path(path)
    if path.suffix=='.zip':
        with zipfile.ZipFile(path) as z:
            raw = z.read('invsqrt.kmb')
    else:
        raw = path.read_bytes()
    return raw,km.Circuit.from_file(io.BytesIO(raw),format='kmb')


def compact(circuit):
    assert set(circuit.register_data)=={'x'}
    buf = io.BytesIO()
    circuit.to_file(buf,format='kmx')
    lines = buf.getvalue().decode().splitlines()
    pins = list(circuit.register_data['x'])
    assert all(str(q).startswith('q') for q in pins)
    pins = {int(str(q)[1:]):j for j,q in enumerate(pins)}
    intervals = []
    live = {}
    depth = 0
    for idx,line in enumerate(lines):
        op = line.split()[0]
        wires = list(map(int,re.findall(r'q(\d+)',line)))
        for q in wires:
            if q not in pins and q not in live:
                live[q] = idx
        if op=='HMR' and not depth and ' if ' not in line:
            q = wires[0]
            if q not in pins:
                intervals.append((live.pop(q),idx,q))
        if op=='PUSH_CONDITION':
            depth += 1
        elif op=='POP_CONDITION':
            depth -= 1
        assert depth>=0
    assert depth==0
    intervals += [(start,len(lines),q) for q,start in live.items()]
    intervals.sort()
    ends,free = [],[]
    allocated = len(pins)
    starts = {}
    for start,end,q in intervals:
        while ends and ends[0][0]<start:
            _,physical = heapq.heappop(ends)
            heapq.heappush(free,physical)
        if free:
            physical = heapq.heappop(free)
        else:
            physical = allocated
            allocated += 1
        starts.setdefault(start,[]).append((q,physical))
        heapq.heappush(ends,(end,physical))
    mapping = pins.copy()
    output = []
    for idx,line in enumerate(lines):
        mapping.update(starts.get(idx,[]))
        output.append(re.sub(r'q(\d+)',lambda m:'q'+str(mapping[int(m[1])]),line))
    result = km.Circuit('\n'.join(output)+'\n')
    assert result.num_qubits<=circuit.num_qubits
    return result,dict(before=circuit.num_qubits,after=result.num_qubits,
                       lifetimes=len(intervals),pinned=len(pins))


def survey(paths):
    seen = set()
    for path in paths:
        raw,circuit = read(path)
        digest = hashlib.sha256(raw).hexdigest()
        if digest in seen:
            continue
        seen.add(digest)
        result,stats = compact(circuit)
        print(json.dumps(dict(path=str(path),sha256=digest,**stats)),flush=True)


if __name__=='__main__':
    paths = sys.argv[1:]
    if len(paths)==1 and Path(paths[0]).is_dir():
        paths = sorted(Path(paths[0]).rglob('invsqrt.kmb'))
    survey(paths)
