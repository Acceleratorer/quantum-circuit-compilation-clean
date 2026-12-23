"""Test linear rewiring across the entire ANGLE chain with arbitrary dead words."""
import io
import json
from pathlib import Path
import sys
import zipfile

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exp-211"))
from loader_scan import pack, trace_loader, unused_angles


def reduce_pair(x, y, basis):
    while x and x.bit_length() in basis:
        a,b = basis[x.bit_length()]
        x ^= a
        y ^= b
    return x,y


def insert(basis, x, y):
    x,y = reduce_pair(x,y,basis)
    if x:
        basis[x.bit_length()] = x,y
    return y if not x else 0


def intersection(columns, mask):
    # Kernel of projection onto the live rows, mapped back to all rows.
    basis, result = {}, {}
    for x in columns:
        dep = insert(basis,x & ~mask,x)
        if dep:
            insert(result,dep,0)
    return [x for x,_ in result.values()]


def path_spaces(features, masks):
    n = len(features)
    left = [[]]
    for k in range(n):
        left.append(intersection(features[k]+left[k],masks[k]))
    right = [[] for _ in range(n)]
    right[-1] = [1 << j for j in range(masks[-1].bit_length()) if masks[-1] >> j & 1]
    for k in range(n-2,-1,-1):
        right[k] = intersection(features[k+1]+right[k+1],masks[k])
    return left,right


def possible(columns, target):
    # A coordinate can be zero if its particular solution is zero there
    # or a kernel vector can toggle that coordinate.
    basis = {}
    free = 0
    for j,x in enumerate(columns):
        free |= insert(basis,x,1<<j)
    residual, coeff = reduce_pair(target,0,basis)
    assert not residual
    return free | ~coeff


def near_possible(columns, mask, n, targets):
    # Reduce all live unit vectors to syndromes. Equal syndromes allow
    # two row edits, and a zero syndrome allows one. Track changed gates.
    basis = {}
    free = 0
    for i,x in enumerate(columns):
        free |= insert(basis,x,1<<i)
    coordinate_mask = (1<<len(columns))-1
    hits = {0:(0,0)}
    single = double = free
    for j in range(n):
        if mask>>j & 1:
            continue
        v,c = reduce_pair(1<<j,0,basis)
        # Clear lower pivots even when a higher bit is not a pivot.
        residual = 0
        while v:
            bit = 1<<(v.bit_length()-1)
            residual |= bit
            v,c = reduce_pair(v^bit,c,basis)
        if not residual:
            single |= c
        if residual in hits:
            first,changes = hits[residual]
            changes |= first ^ c
            double |= changes
            hits[residual] = first,changes
        else:
            hits[residual] = c,0
    used = 0
    for t in targets:
        v,c = reduce_pair(t & ~mask,0,basis)
        assert not v
        used |= c
    return (coordinate_mask ^ used) | single, (coordinate_mask ^ used) | double


def scan(archive):
    with zipfile.ZipFile(archive) as source:
        p = dict(np.load(io.BytesIO(source.read("dfthcsos/submission.npz"))))
        words = p["angle_words"].astype(int)
        dead = unused_angles(words,p["tree_edges"])
        n = len(words)
        full = (1<<n)-1
        affine = [full]+[pack(np.arange(n)>>i & 1) for i in range(11)]
        tables, counts = [], []
        for k in range(15):
            gates,trials,_,target,_ = trace_loader(source,k,words,dead)
            features = []
            for _,pos,state in trials:
                _,_,a,b = gates[pos]
                v = state[a]&state[b]
                assert v >> n == v & full
                features.append(v & full)
            # An input parity unchanged in both directions is an available
            # address function. Keep its baseline values as free features.
            basis, carriers = {}, []
            for t in target[11:46]:
                v = insert(basis,(t>>n)^(t&full),t&full)
                if v:
                    carriers.append(v)
            tables.append(features+affine+carriers)
            counts.append(len(features))
    candidates = [(1<<count)-1 for count in counts]
    local = candidates.copy()
    one, two = local.copy(),local.copy()
    dimensions = []
    for j in range(5):
        masks = [pack(x) for x in dead[:,j::5].T]
        left,right = path_spaces(tables,masks)
        dimensions.append([len(x) for x in left[1:]])
        prev = 0
        for k,col in enumerate(words[:,j::5].T):
            delta = col ^ prev
            prev = col
            unconstrained = masks[k] | (masks[k-1] if k else 0)
            trimmed = [x & ~unconstrained for x in tables[k]]
            s,d = near_possible(trimmed,unconstrained,n,[pack(delta>>bit & 1) for bit in range(7)])
            one[k] &= s
            two[k] &= d
            for bit in range(7):
                target = pack(delta>>bit & 1)
                candidates[k] &= possible(tables[k]+left[k]+right[k],target)
                local[k] &= possible(trimmed,target & ~unconstrained)
    def unpack(m):
        return [i for i in range(m.bit_length()) if m>>i&1]
    assert all((a & b)==a for a,b in zip(candidates,local))
    return dict(products=sum(counts), local=list(map(unpack,local)),
                one=list(map(unpack,one)),two=list(map(unpack,two)),
                chain=list(map(unpack,candidates)),forward_dimensions=dimensions)


if __name__ == "__main__":
    print(json.dumps(scan(sys.argv[1]),indent=2))
