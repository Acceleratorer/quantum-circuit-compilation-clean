"""Search for a 13-switch lane on partial input domains."""
from itertools import combinations
from pathlib import Path
import io
import sys
import zipfile
import random
import json
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"exp-221"))
from route import states,km
from bounds import rank,cuts,LinearConstraint,milp

pairs = list(combinations(range(11),2))
cp = cuts((0,7,25,30,43,44,50,53))
matrix = np.array([((cp>>i)^(cp>>j))&1 for i,j in pairs])
parities = [sum(1<<v for v in range(1024) if (x&v).bit_count()%2) for x in range(1024)]


def load(archive):
    with zipfile.ZipFile(archive) as z:
        buf = io.BytesIO()
        km.Circuit.from_file(io.BytesIO(z.read("invsqrt.kmb")),format="kmb").to_file(buf,format="kmx")
    t = states(buf.getvalue().decode().splitlines())
    def lane(p):
        return [tuple(sum(((s[34839][k+p]>>(2*j+p))&1)<<(k//2) for k in range(0,20,2))
                      for j in range(min(i+1,10))) for i,s in enumerate(t)]
    assert lane(0)==lane(1)
    return lane(0)


def span(cols):
    v = {0}
    for c in cols:
        v.update({x^c for x in v})
    return v


def distances(V):
    return np.array([rank(x^y for x,y in zip(V[i],V[j])) for i,j in pairs])


def strengthen(V):
    d = distances(V)
    A,B = list(matrix),list(d)
    for i in range(9):
        rows = [pairs.index((i,j)) for j in range(i+1,11)]
        chosen = set(range(1024))-span(V[i])
        costs = []
        for j in range(i+1,11):
            basis = span([a^b for a,b in zip(V[i],V[j])])
            costs.append([int(x ^ V[j][i+1] not in basis) for x in chosen])
        costs = np.array(costs)
        for mask in range(1,1<<len(rows)):
            use = [k for k in range(len(rows)) if mask>>k&1]
            inc = costs[use].sum(0).min()
            if inc:
                ids = [rows[k] for k in use]
                A.append(matrix[ids].sum(0))
                B.append(d[ids].sum()+inc)
    return np.array(A),np.array(B)


def options(a,b):
    # Map every attainable difference u to a witness a*x. The parity
    # must vanish on a*ker(a+b) before a rank decrease is possible.
    out = {0:0}
    valid = (1<<1024)-1
    for x,y in zip(a,b):
        z = x^y
        if z in out:
            valid &= ~parities[out[z]^x]
        else:
            out.update({k^z:w^x for k,w in out.items()})
    return out,valid


def moves(V,remaining,rng):
    gap = remaining@matrix.T-distances(V)
    assert min(gap)>=0
    info = {k:options(V[i],V[j]) for k,(i,j) in enumerate(pairs) if gap[k]<=1}
    order = list(np.flatnonzero(remaining))
    rng.shuffle(order)
    for c in order:
        tight = [info[k] for k in info if gap[k]==0 and matrix[k,c]]
        loose = [info[k] for k in info if gap[k]==1 and matrix[k,c]]
        assert tight
        allowed = set.intersection(*(set(t) for t,_ in tight))-{0}
        for u in sorted(allowed,key=int.bit_count):
            vs = parities[0]^((1<<1024)-1)
            vs &= ~parities[u]
            for t,valid in tight:
                vs &= valid & parities[t[u]]
            for t,valid in loose:
                if u not in t:
                    vs &= valid
            while vs:
                bit = vs & -vs
                yield int(c),u,bit.bit_length()-1
                vs ^= bit


def step(V,c,u,v):
    return [tuple(x^u if (v&x).bit_count()%2 else x for x in a) if int(cp[c])>>i&1 else a
            for i,a in enumerate(V)]


def run(V,trials,limit):
    A,B = strengthen(V)
    rng = random.Random(222)
    report = dict(constraints=len(B),depths=[],best=[])
    for trial in range(trials):
        res = milp(np.array([rng.random() for _ in cp]),integrality=1,
                   constraints=[LinearConstraint(A,B,np.inf),LinearConstraint(np.ones(len(cp)),13,13)])
        assert res.success
        profile = np.rint(res.x).astype(int)
        nodes = 0
        deepest = []
        def search(W,x,path):
            nonlocal nodes,deepest
            nodes += 1
            if len(path)>len(deepest):
                deepest = path
            if len(path)==13:
                assert not distances(W).any()
                return True
            for c,u,v in moves(W,x,rng):
                if nodes>=limit:
                    break
                y = x.copy()
                y[c] -= 1
                if search(step(W,c,u,v),y,path+[(int(cp[c]),u,v)]):
                    return True
            return False
        done = search(V,profile,[])
        report["depths"].append([nodes,len(deepest)])
        if len(deepest)>len(report["best"]):
            report.update(best=deepest,profile=[int(x) for x in np.repeat(cp,profile)])
        print(trial,nodes,len(deepest),file=sys.stderr,flush=True)
        if done:
            break
    return report


if __name__=="__main__":
    print(json.dumps(run(load(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])),indent=2))
