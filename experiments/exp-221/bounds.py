"""Pairwise switch bounds for partially specified inverse routing maps."""
from itertools import combinations
import io
import json
import sys
import zipfile
import numpy as np
from scipy.optimize import milp,LinearConstraint

from route import states, incoming, solve, km


def rank(rows):
    pivots = {}
    for x in rows:
        while x:
            k = x.bit_length()
            if k not in pivots:
                pivots[k] = x
                break
            x ^= pivots[k]
    return len(pivots)


def cuts(s):
    # Normalize the last class to zero. Complementing a control only
    # adds an unconditional linear gate.
    values = {a&31 | ((a>>5)<<7) for a in s}
    for j in (6,7,9,10):
        values.update({a^((1<<j)-1) for a in values})
    assert len(values)==128
    return np.array(sorted(values-{0}))


def bounds(archive):
    with zipfile.ZipFile(archive) as z:
        buf = io.BytesIO()
        km.Circuit.from_file(io.BytesIO(z.read("invsqrt.kmb")),format="kmb").to_file(buf,format="kmx")
    maps = [t[34839][:20] for t in states(buf.getvalue().decode().splitlines())]
    pairs = list(combinations(range(11),2))
    demand = []
    for i,j in pairs:
        mask = (1<<min(20,2*i+2))-1
        demand.append(rank((x^y)&mask for x,y in zip(maps[i],maps[j])))
    results = []
    for s in incoming():
        c = cuts(s)
        matrix = np.array([((c>>i)^(c>>j))&1 for i,j in pairs])
        result = milp(np.ones(len(c)),integrality=1,
                      constraints=LinearConstraint(matrix,demand,np.inf),
                      options={"mip_rel_gap":0})
        assert result.success and abs(result.fun-result.mip_dual_bound)<1e-6
        assert np.all(matrix@np.rint(result.x)>=demand)
        results.append((round(result.fun),solve(s,3)[0],s))
    parent = next(row for row in results if row[2]==(0,7,25,30,43,44,50,53))
    return dict(demand=demand,parent=parent,encodings=len(results),
                histogram={k:sum(x[0]==k for x in results) for k in sorted(set(x[0] for x in results))},
                best=sorted(results,key=lambda x:x[0]+x[1])[:5])


if __name__=="__main__":
    print(json.dumps(bounds(sys.argv[1]),indent=2))
