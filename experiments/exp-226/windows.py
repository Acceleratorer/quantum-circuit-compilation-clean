"""Find AND-count reductions in quadratic reversible InvSqrt windows."""
from pathlib import Path
import sys
import json
import re

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-225'))
from affine import load


def multiply(a,b):
    out = set()
    for x in a:
        for y in b:
            v = x|y
            if v in out:
                out.remove(v)
            else:
                out.add(v)
    return out


def basis(rows):
    result = {}
    for row in rows:
        v = set(row)
        while v:
            k = max(v)
            if k not in result:
                result[k] = v
                break
            v ^= result[k]
    return list(result.values())


def matrix_rank(rows):
    result = {}
    for x in rows:
        while x:
            k = x.bit_length()
            if k not in result:
                result[k] = x
                break
            x ^= result[k]
    return len(result)


def quadratic_cost(polynomial):
    rows = [0]*36
    for monomial in polynomial:
        assert monomial.bit_count()==2
        a = monomial & -monomial
        b = monomial ^ a
        rows[a.bit_length()-1] ^= b
        rows[b.bit_length()-1] ^= a
    rank = matrix_rank(rows)
    assert rank%2==0
    return rank//2


def scan(lines):
    q = [{1<<i} for i in range(36)]
    start = 0
    gates = []
    records = []
    condition = None

    def finish(stop):
        nonlocal q,start,gates
        if len(gates)>1:
            forms = basis([{x for x in p if x.bit_count()>1} for p in q])
            # Decompose each independent quadratic form separately. This
            # is an upper bound and permits sharing only identical forms.
            cost = sum(quadratic_cost(p) for p in forms)
            records.append(dict(start=start,stop=stop,gates=gates,rank=len(forms),cost=cost,
                                condition=condition))
        q = [{1<<i} for i in range(36)]
        start = stop
        gates = []

    for idx,line in enumerate(lines):
        parts = line.split()
        op = parts[0]
        if op not in ('X','CX','SWAP','CCX'):
            finish(idx)
            start = idx+1
            condition = None
            continue
        predicate = parts[-1] if 'if' in parts else ''
        if condition is not None and predicate != condition:
            finish(idx)
        condition = predicate
        wires = list(map(int,re.findall(r'q(\d+)',line)))
        if op=='CCX':
            a,b,t = wires
            if any(x.bit_count()>1 for x in q[a]|q[b]):
                finish(idx)
            value = multiply(q[a],q[b])
            q[t] ^= value
            gates.append(idx)
        elif op=='CX':
            a,b = wires
            q[b] ^= q[a]
        elif op=='SWAP':
            a,b = wires
            q[a],q[b] = q[b],q[a]
        else:
            q[wires[0]] ^= {0}
    finish(len(lines))
    return dict(windows=len(records),ccx=sum(len(r['gates']) for r in records),
                deficient=[r for r in records if r['rank']<len(r['gates'])],
                candidates=[r for r in records if r['cost']<len(r['gates'])])


if __name__=='__main__':
    print(json.dumps(scan(load(sys.argv[1])),indent=2))
