"""Contract single-AND, single-measurement inverse windows symbolically."""
from pathlib import Path
import sys
import re
import json

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-225'))
from affine import load,km
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-226'))
from windows import multiply


def discover(lines):
    last = {}
    for i,s in enumerate(lines):
        for b in re.findall(r'b\d+',s):
            last[b] = i
    for i,s in enumerate(lines):
        p = s.split()
        if p[0]!='CCX' or 'if' in p:
            continue
        for k in range(i+1,min(i+150,len(lines))):
            q = lines[k].split()
            if q[0] in ('CCX','CCZ','CSWAP','Z_POW','PUSH_CONDITION','POP_CONDITION'):
                break
            if q[0]=='HMR':
                if q[1]!=p[3] or 'if' in q:
                    break
                end = last[q[2]]
                part = lines[i+1:end+1]
                if any(q[2] in re.findall(r'b\d+',x) for x in lines[i+1:k]):
                    break
                if end>=k+100 or any(x.split()[0] not in ('CX','CZ','SWAP','X','Z','NEG','BIT_INVERT','HMR') for x in part):
                    break
                if sum(x.startswith('HMR') for x in part)!=1:
                    break
                if any(b!=q[2] for x in part for b in re.findall(r'b\d+',x)):
                    break
                yield i,end
                break


def zero_before(lines):
    zero = set(range(22,36))
    result = []
    depth = 0
    for line in lines:
        result.append(zero.copy())
        op = line.split()[0]
        w = list(map(int,re.findall(r'q(\d+)',line)))
        if op=='X':
            zero.discard(w[0])
        elif op=='CX' and w[0] not in zero:
            zero.discard(w[1])
        elif op=='CCX' and not any(x in zero for x in w[:2]):
            zero.discard(w[2])
        elif op in ('SWAP','CSWAP'):
            a,b = w[-2:]
            if ' if ' in line or depth or op=='CSWAP':
                if a not in zero or b not in zero:
                    zero.discard(a)
                    zero.discard(b)
            else:
                va,vb = a in zero,b in zero
                zero.discard(a)
                zero.discard(b)
                if va: zero.add(b)
                if vb: zero.add(a)
        elif op=='HMR' and not depth and ' if ' not in line:
            zero.add(w[0])
        if op=='PUSH_CONDITION': depth += 1
        elif op=='POP_CONDITION': depth -= 1
    return result


def inverse(rows):
    a = rows.copy()
    b = [1<<i for i in range(len(a))]
    ops = []
    for j in range(len(a)):
        k = next((k for k in range(j,len(a)) if a[k]>>j&1),None)
        if k is None: return None
        if k!=j:
            a[j],a[k] = a[k],a[j]
            b[j],b[k] = b[k],b[j]
            ops.append(('SWAP',j,k))
        for k in range(len(a)):
            if k!=j and a[k]>>j&1:
                a[k] ^= a[j]
                b[k] ^= b[j]
                ops.append(('CX',j,k))
    return b,list(reversed(ops))


def rewrite(lines,start,end):
    a,b,t = map(int,re.findall(r'q(\d+)',lines[start]))
    q = [{1<<i} if i!=t else set() for i in range(36)]
    q[t] = {1<<a|1<<b}
    measured = None
    bit = {1<<36}
    phase = set()
    for line in lines[start+1:end+1]:
        parts = line.split()
        op = parts[0]
        w = list(map(int,re.findall(r'q(\d+)',line)))
        condition = bit if 'if' in parts else {0}
        if op=='HMR':
            measured = w[0]
            phase ^= multiply(bit,q[measured])
            q[measured] = set()
        elif op=='BIT_INVERT':
            bit ^= condition
        elif op=='X':
            q[w[0]] ^= condition
        elif op=='CX':
            q[w[1]] ^= multiply(q[w[0]],condition)
        elif op=='SWAP':
            delta = multiply(q[w[0]]^q[w[1]],condition)
            q[w[0]] ^= delta
            q[w[1]] ^= delta
        else:
            p = {0}
            for wire in w:
                p = multiply(p,q[wire])
            phase ^= multiply(p,condition)
    if measured!=t or q[t] or any(x>>36 for row in q for x in row) or any(x>>36 for x in phase):
        return None,'random_outcome_dependence'
    product = 1<<a|1<<b
    if any(x.bit_count()>1 and x!=product for row in q for x in row):
        return None,'nonlinear_data'
    wires = [i for i in range(36) if i!=t]
    order = {wire:i for i,wire in enumerate(wires)}
    rows = [sum((1<<order[k]) for k in wires if 1<<k in q[j]) for j in wires]
    inv = inverse(rows)
    if inv is None: return None,'singular_linear_part'
    invrows,linear = inv
    direction = sum((product in q[wire])<<i for i,wire in enumerate(wires))
    u = sum(((row&direction).bit_count()%2)<<i for i,row in enumerate(invrows))
    if u>>order[a]&1 or u>>order[b]&1:
        return None,'control_changed'
    out = []
    for term in sorted(phase):
        support = [f'q{k}' for k in wires if term>>k&1]
        if len(support)>3: return None,'higher_phase_degree'
        op = ('NEG','Z','CZ','CCZ')[len(support)]
        out.append(' '.join([op]+support))
    if u:
        r = (u&-u).bit_length()-1
        fanout = [f'CX q{wires[r]} q{wires[k]}' for k in range(35) if k!=r and u>>k&1]
        out += fanout+[f'CCX q{a} q{b} q{wires[r]}']+fanout
    out += [f'{op} q{wires[i]} q{wires[j]}' for op,i,j in linear]
    out += [f'X q{wire}' for wire in wires if 0 in q[wire]]
    return out,dict(temporary=t,before=1,after=int(bool(u))+sum(s.startswith('CCZ ') for s in out))


def screen(lines):
    zero = zero_before(lines)
    records = []
    for start,end in discover(lines):
        target = int(re.findall(r'q(\d+)',lines[start])[-1])
        if target not in zero[start]:
            records.append(dict(start=start,end=end,status='not_known_zero'))
            continue
        replacement,status = rewrite(lines,start,end)
        records.append(dict(start=start,end=end,status=status,
                            replacement=replacement))
    return records


def combine(lines,records):
    out = []
    end = 0
    accepted = []
    for row in records:
        if not isinstance(row['status'],dict) or row['status']['after']>row['status']['before']:
            continue
        if row['start']<end:
            continue
        out += lines[end:row['start']]+row['replacement']
        end = row['end']+1
        accepted.append(row['start'])
    out += lines[end:]
    return out,accepted


if __name__=='__main__':
    print(json.dumps(screen(load(sys.argv[1])),indent=2))
