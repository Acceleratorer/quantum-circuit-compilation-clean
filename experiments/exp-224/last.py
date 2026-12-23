"""Right-hand switch feasibility with shared partial linear extensions."""
from pathlib import Path
import json
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"exp-223"))
from extend import normal_space
from search import load, pairs, matrix, cp, distances, parities


def add(basis,x,y):
    while x:
        k = x.bit_length()
        if k not in basis:
            basis[k] = x,y
            return 0
        a,b = basis[k]
        x ^= a
        y ^= b
    return y


def dual(cols,w):
    # Return one linear functional on the output for every attainable
    # restriction of v to the shared input prefix.
    lookup = {0:0}
    for bit in range(w):
        z = sum(((x>>bit)&1)<<j for j,x in enumerate(cols))
        if z not in lookup:
            lookup.update({k^z:a^(1<<bit) for k,a in lookup.items()})
    return lookup


def right(V,edges,w=10):
    # edges are (i,j,separated) for all tight pairs.
    base = {}
    fixed = [[] for _ in range(w+1)]
    for i,a in enumerate(V):
        for k in range(w):
            b = sum(((x>>k)&1)<<j for j,x in enumerate(a))
            fixed[len(a)].append((1<<(i*w+k),b))
    sep = []
    y_constraints = []
    for i,j,split in edges:
        d = [x^y for x,y in zip(V[i],V[j])]
        for h in normal_space(d,w):
            add(base,(h<<(w*i))^(h<<(w*j)),0)
            if split:
                y_constraints.append((h<<(w*i),0))
        if split:
            sep.append((i,j,(1<<len(d))-1,dual(d,w)))
    assert sep
    sep.sort(key=lambda t:t[2])
    for v in range(1,1<<w):
        if any(not v&mask or (v&mask) not in lookup for _,_,mask,lookup in sep):
            continue
        B = base.copy()
        extra = []
        for i,j,mask,lookup in sep:
            h = lookup[v&mask]
            if add(B,(h<<(w*i))^(h<<(w*j)),v):
                break
            extra.append((h<<(w*i),1))
        else:
            possible = check(B,fixed,y_constraints+extra,v,w)
            if possible:
                yield v,possible


def check(B,fixed,conditions,v,w):
    # Process the highest set bit of u in descending order. At bit j,
    # image freedom for column j contains that of every lower column.
    mask = (1<<(1<<w))-1
    available = mask & ~parities[v] & ~1
    solutions = 0
    for k in range(w,0,-1):
        for x,b in fixed[k]:
            if add(B,x,b)&((1<<k)-1):
                return 0
        if available & ((1<<(1<<k))-1):
            C = B.copy()
            ok = available & ((1<<(1<<k))-(1<<(1<<(k-1))))
            for x,rhs in conditions:
                # A dependency fixes an output parity as a linear form in u.
                b = add(C,x,rhs<<w)
                p = parities[b&((1<<w)-1)]
                ok &= p if b>>w else ~p
                if not ok:
                    break
            solutions |= ok
    return solutions


def profile_edges(V,profile):
    ids = [int(np.searchsorted(cp,c)) for c in profile]
    assert list(cp[ids])==profile
    gap = matrix[:,ids].sum(1)-distances(V)
    assert min(gap)>=0
    for c in sorted(set(profile)):
        yield c,[(i,j,((c>>i)^(c>>j))&1) for (i,j),g in zip(pairs,gap) if not g]


def screen(V,profile):
    return {c:sum(us.bit_count() for _,us in right(V,edges))
            for c,edges in profile_edges(V,profile)}


if __name__=="__main__":
    V = load(sys.argv[1])
    for item in json.loads(Path(sys.argv[2]).read_text()):
        counts = screen(V,item["profile"])
        print(json.dumps(dict(profile=item["profile"],counts=counts,total=sum(counts.values()))),flush=True)
