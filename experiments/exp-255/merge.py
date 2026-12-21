"""Exact CCX/CCZ pair merging across conservatively commuting gates."""
from collections import Counter
import hashlib
import io
import json
from pathlib import Path
import sys

import kickmix as km

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-254'))
from cancel import cancel,commute,descriptor


def replacement(a,b):
    if a is None or b is None or a[0]!=b[0]: return None
    name,u,_ = a
    _,v,_ = b
    if name=='CCX':
        if set(u[:2])==set(v[:2]) and u[2]!=v[2]:
            c,d = u[:2]
            t,s = u[2],v[2]
            return [f'CX q{t} q{s}',f'CCX q{c} q{d} q{t}',f'CX q{t} q{s}']
        common = set(u[:2])&set(v[:2])
        if u[2]==v[2] and len(common)==1:
            c = next(iter(common))
            d = next(iter(set(u[:2])-common))
            e = next(iter(set(v[:2])-common))
            t = u[2]
            return [f'CX q{d} q{e}',f'CCX q{c} q{e} q{t}',f'CX q{d} q{e}']
    if name=='CCZ':
        common = set(u)&set(v)
        if len(common)==2:
            c,d = sorted(common)
            e = next(iter(set(u)-common))
            f = next(iter(set(v)-common))
            return [f'CX q{e} q{f}',f'CCZ q{c} q{d} q{f}',f'CX q{e} q{f}']
    return None


def one_pass(text,window=256):
    output,descriptions = [],[]
    merges = Counter()
    for line in text.splitlines():
        current = descriptor(line)
        found = False
        if current is not None and current[0] in ('CCX','CCZ'):
            for index in range(len(output)-1,max(-1,len(output)-window-1),-1):
                previous = descriptions[index]
                new = replacement(previous,current)
                if new is not None:
                    # Current moves backward across the intervening gates.
                    # Its commutation with each has already been checked.
                    output[index:index+1] = new
                    descriptions[index:index+1] = [descriptor(g) for g in new]
                    merges[current[0]] += 1
                    found = True
                    break
                if not commute(current,previous): break
        if not found:
            output.append(line)
            descriptions.append(current)
    return '\n'.join(output)+'\n',dict(merges)


def optimize(text,expand=False):
    expanded = 0
    if expand:
        lines=[]
        for line in text.splitlines():
            d = descriptor(line)
            if d is not None and d[0]=='CSWAP':
                a,b,c = d[1]
                lines.extend([f'CX q{b} q{c}',f'CCX q{a} q{c} q{b}',f'CX q{b} q{c}'])
                expanded += 1
            else: lines.append(line)
        text = '\n'.join(lines)+'\n'
    stages=[]
    for iteration in range(5):
        text,removed = cancel(text)
        text,merged = one_pass(text)
        stages.append(dict(iteration=iteration,cancelled=removed,merged=merged))
        if not merged: break
    text,removed = cancel(text)
    return text,dict(expanded_cswaps=expanded,stages=stages,final_cancelled=removed)


def run(source,output):
    root = Path(output)
    assert not root.exists(),'Use a new output directory'
    root.mkdir(parents=True)
    original = km.Circuit.from_file(source,format='kmb')
    stream = io.BytesIO()
    original.to_file(stream,format='kmx')
    text = stream.getvalue().decode()
    before = int(original.operation_statistics().num_toffoli_like)
    report = dict(source_sha256=hashlib.sha256(Path(source).read_bytes()).hexdigest(),
                  parent_static_toffoli=before,parent_qubits=original.num_qubits,variants=[])
    for name,expand in [('native',False),('expanded_cswap',True)]:
        updated,record = optimize(text,expand)
        c = km.Circuit(updated)
        count = int(c.operation_statistics().num_toffoli_like)
        saving = sum(sum(s['merged'].values())+sum(s['cancelled'].get(k,0) for k in ('CCX','CCZ','CSWAP'))
                     for s in record['stages'])
        saving += sum(record['final_cancelled'].get(k,0) for k in ('CCX','CCZ','CSWAP'))
        assert count==before-saving and c.num_qubits<=original.num_qubits
        destination = root/f'{name}.kmb'
        c.to_file(destination,format='kmb')
        row = dict(name=name,static_toffoli=count,qubits=c.num_qubits,
                   sha256=hashlib.sha256(destination.read_bytes()).hexdigest(),
                   improves_static_resource=count<before or c.num_qubits<original.num_qubits,**record)
        report['variants'].append(row)
        print(json.dumps(row),flush=True)
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__': run(*sys.argv[1:])
