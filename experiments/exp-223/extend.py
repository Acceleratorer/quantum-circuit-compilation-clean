"""Prune partial switch sequences with simultaneous linear extension tests."""
import sys
from pathlib import Path
import json
import random
from collections import Counter
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"exp-222"))
from search import load, pairs, matrix, cp, moves, step, distances, strengthen, LinearConstraint, milp


def normal_space(cols, width=10):
    piv = {}
    for x in cols:
        while x:
            k = x.bit_length()-1
            if k not in piv:
                piv[k] = x
                break
            x ^= piv[k]
    for j in range(width):
        if j in piv:
            continue
        x = 1<<j
        for k in sorted(piv):
            if (x&piv[k]).bit_count()%2:
                x |= 1<<k
        yield x


def consistent(V,gap,width=10):
    # Pack the right hand sides for all columns into a single bit vector.
    basis = {}
    def add(row,b):
        while row:
            k = row.bit_length()
            if k not in basis:
                basis[k] = row,b
                return True
            a,c = basis[k]
            row ^= a
            b ^= c
        return b==0

    # Insert the longest maps first. Every new constraint applies to
    # a prefix contained in the prefixes of all earlier constraints.
    eq = []
    for (i,j),g in zip(pairs,gap):
        if g:
            continue
        for h in normal_space((a^b for a,b in zip(V[i],V[j])),width):
            eq.append((h<<(width*i))^(h<<(width*j)))
    for x in eq:
        add(x,0)
    for i in reversed(range(len(V))):
        for bit in range(width):
            row = 1<<(width*i+bit)
            b = sum(((x>>bit)&1)<<k for k,x in enumerate(V[i]))
            # Higher columns of this map are unspecified. Eliminate
            # with earlier pivots, checking only its known prefix.
            while row:
                k = row.bit_length()
                if k not in basis:
                    basis[k] = row,b
                    break
                a,c = basis[k]
                row ^= a
                b ^= c
            if not row and b & ((1<<len(V[i]))-1):
                return False
    return True


def run(V,trials,limit):
    A,B = strengthen(V)
    rng = random.Random(222)
    report = []
    for trial in range(trials):
        res = milp(np.array([rng.random() for _ in cp]),integrality=1,
                   constraints=[LinearConstraint(A,B,np.inf),LinearConstraint(np.ones(len(cp)),13,13)])
        assert res.success
        profile = np.rint(res.x).astype(int)
        counts = Counter()
        best = []
        def search(W,x,path):
            nonlocal best
            counts['visited'] += 1
            gap = matrix@x-distances(W)
            assert min(gap)>=0
            if not consistent(W,gap):
                counts['inconsistent'] += 1
                return False
            if len(path)>len(best):
                best = path
            if len(path)==13:
                return True
            for c,u,v in moves(W,x,rng):
                if counts['visited']>=limit:
                    break
                y = x.copy()
                y[c] -= 1
                if search(step(W,c,u,v),y,path+[(int(cp[c]),u,v)]):
                    return True
            return False
        done = search(V,profile,[])
        row = dict(profile=[int(x) for x in np.repeat(cp,profile)],counts=counts,best=best)
        report.append(row)
        print(trial,dict(counts),len(best),file=sys.stderr,flush=True)
        if done:
            break
    return report


if __name__=="__main__":
    print(json.dumps(run(load(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])),indent=2))
