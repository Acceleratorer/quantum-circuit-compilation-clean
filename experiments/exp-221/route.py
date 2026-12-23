"""Exact activation search on the reachable magnitude subspaces of exp-208."""
import io
import json
import re
import sys
from pathlib import Path
import zipfile
import kickmix as km

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"exp-220"))
from encodings_scan import incoming
from tail import solve


def states(lines):
    result = []
    for j in range(11):
        flags = {31:(j<5)^(j<1),29:j<3,28:(j<8)^(j<4)^(j<2),
                 25:j<6,26:j<7,33:j<9,32:j<10}
        q = [1<<i if i < min(22,2*j+2) else 0 for i in range(36)]
        for i,v in flags.items():
            q[i] = int(v)<<22
        snapshots = {}
        for i in range(35326,34745,-1):
            snapshots[i+1] = q.copy()
            op = lines[i].split()[0]
            w = list(map(int,re.findall(r'q(\d+)',lines[i])))
            if op=='CX':
                q[w[1]] ^= q[w[0]]
            elif op=='SWAP':
                a,b = w
                q[a],q[b] = q[b],q[a]
            elif op=='CSWAP':
                a,b,c = w
                assert q[a] in (0,1<<22)
                if q[a]:
                    q[b],q[c] = q[c],q[b]
            else:
                assert op in ('CZ','Z')
        result.append(snapshots)
    return result


def valid(lines,states,lo,hi):
    ops = [(s.split()[0],list(map(int,re.findall(r'q(\d+)',s)))) for s in lines[lo:hi]]
    n = sum(op=='CSWAP' for op,w in ops)
    allowed = []
    for snapshots in states:
        good = []
        for pattern in range(1<<n):
            q = snapshots[lo].copy()
            x = pattern
            for op,w in ops:
                if op=='CX':
                    q[w[1]] ^= q[w[0]]
                elif op=='CSWAP':
                    a,b,c = w
                    if x&1:
                        q[b],q[c] = q[c],q[b]
                    x >>= 1
                else:
                    assert op=='CZ'
            if q==snapshots[hi]:
                good.append(pattern)
        assert good
        allowed.append(good)
    return n,allowed


def constraints(s):
    columns = [((a&31) | ((a>>5)<<7)) for a in s]
    # F8 stripped of F7 equals the indicator of class 7.
    columns += [(1<<j)-1 for j in (6,7,9,10,11)]
    return [v for v in range(1,2048) if all((v&c).bit_count()%2==0 for c in columns)]


def cheapest(n,allowed,tests):
    # Build all attainable check syndromes, tracking bits that changed
    # relative to the last class. A constant switch is a free permutation.
    best = n+1
    for anchor in allowed[-1]:
        dp = {(0,0)}
        for j,options in enumerate(allowed[:-1]):
            codes = [(v^anchor,sum((v^anchor)<<(n*k) for k,t in enumerate(tests) if t>>j&1))
                     for v in options]
            dp = {(syndrome^code,used|v) for syndrome,used in dp for v,code in codes}
        best = min([best]+[used.bit_count() for syndrome,used in dp if not syndrome])
    return best if best<=n else None


def run(archive):
    with zipfile.ZipFile(archive) as z:
        buf = io.BytesIO()
        km.Circuit.from_file(io.BytesIO(z.read("invsqrt.kmb")),format="kmb").to_file(buf,format="kmx")
    lines = buf.getvalue().decode().splitlines()
    snapshots = states(lines)
    bands = [valid(lines,snapshots,*bounds) for bounds in
             [(34840,34847),(34848,34855),(34855,34874),(34874,34897),
              (34897,35000),(35000,35110)]]
    assert [n for n,_ in bands]==[4,4,3,3,7,7]
    rows = []
    for s in incoming():
        tests = constraints(s)
        counts = [cheapest(n,a,tests) for n,a in bands]
        if None not in counts:
            rows.append((sum(counts)+solve(s,3)[0],s,counts))
    return dict(options=[[len(x) for x in a] for n,a in bands],compatible=len(rows),best=sorted(rows)[:5])


if __name__=="__main__":
    print(json.dumps(run(sys.argv[1]),indent=2))
