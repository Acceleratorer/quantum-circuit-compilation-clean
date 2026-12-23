"""Fold cubic Boolean phases through unconditional affine windows."""
import re
from contract import multiply,inverse,km


def fold(lines):
    output = []
    changes = []
    segment = []
    start = 0

    def finish():
        if not any(s.startswith('CCZ ') for s in segment) or any(s.startswith('CCZ ') and ' if ' in s for s in segment):
            output.extend(segment)
            return
        q = [{1<<i} for i in range(36)]
        phase = set()
        classical = {}
        oldcost = 0
        for line in segment:
            parts = line.split()
            op = parts[0]
            w = list(map(int,re.findall(r'q(\d+)',line)))
            if op=='X': q[w[0]] ^= {0}
            elif op=='CX': q[w[1]] ^= q[w[0]]
            elif op=='SWAP': q[w[0]],q[w[1]] = q[w[1]],q[w[0]]
            else:
                p = {0}
                for wire in w: p = multiply(p,q[wire])
                if 'if' in parts:
                    bit = parts[-1]
                    if bit not in classical: classical[bit] = 36+len(classical)
                    p = {x | 1<<classical[bit] for x in p}
                phase ^= p
                oldcost += op=='CCZ'
        newcost = sum((p&((1<<36)-1)).bit_count()==3 for p in phase)
        if newcost>=oldcost:
            output.extend(segment)
            return
        out = []
        for p in sorted(phase):
            wires = [f'q{i}' for i in range(36) if p>>i&1]
            c = [bit for bit,j in classical.items() if p>>j&1]
            assert len(c)<=1 and len(wires)<=3
            line = ' '.join([('NEG','Z','CZ','CCZ')[len(wires)]]+wires)
            if c: line += ' if '+c[0]
            out.append(line)
        rows = [sum(1<<j for j in range(36) if 1<<j in p) for p in q]
        _,ops = inverse(rows)
        out += [f'{op} q{i} q{j}' for op,i,j in ops]
        out += [f'X q{i}' for i,p in enumerate(q) if 0 in p]
        output.extend(out)
        changes.append(dict(start=start,stop=start+len(segment),before=oldcost,after=newcost))

    for idx,line in enumerate(lines):
        op = line.split()[0]
        allowed = op in ('Z','CZ','CCZ','NEG') or (op in ('X','CX','SWAP') and ' if ' not in line)
        if allowed:
            if not segment: start = idx
            segment.append(line)
        else:
            finish()
            segment = []
            output.append(line)
    finish()
    return output,changes
