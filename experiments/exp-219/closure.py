"""Reachability of product hyperplanes with a fixed library of first controls."""
import io
import json
from pathlib import Path
import sys
import zipfile

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exp-212"))
from group_scan import groups, insert, trace_loader, unused_angles


def divide(v, basis):
    while v and v.bit_length() in basis:
        v ^= basis[v.bit_length()]
    return v


def relations(first, columns, base, n):
    # Compute every pair (b, first*b) in the original span, modulo affine inputs.
    basis = base.copy()
    deps = {}
    for j,x in enumerate(columns):
        tag = (1 << (n+j-47)) if j >= 47 else 0
        v = divide(((first & x) << (2*n)) | tag, basis)
        if v.bit_length() > 2*n:
            basis[v.bit_length()] = v
        else:
            insert(deps,v)
    return list(deps.values())


def closure(library, selected, n):
    # All unselected features are available for free. Restart whenever
    # a new selected parity makes additional controls accessible.
    known = {}
    while True:
        before = len(known)
        for control, support, pairs in library:
            if not support & selected or divide(control & selected,known):
                continue
            blocked = {bit+n:v<<n for bit,v in known.items()}
            for pair in pairs:
                a = (pair >> n) & selected
                b = pair & selected
                if not (a or b):
                    continue
                v = divide((a << n) | b,blocked)
                if v.bit_length() > n:
                    blocked[v.bit_length()] = v
                elif v:
                    insert(blocked,v)
            odd = 0
            for bit,v in blocked.items():
                if bit > n:
                    continue
                if v.bit_count() % 2:
                    if not odd:
                        odd = v
                        continue
                    v ^= odd
                insert(known,v)
        if len(known)==before or len(known)==selected.bit_count()-1:
            return len(known)


def scan(src,slot,words,unused,focus=None):
    gates,trials,full,target,_ = trace_loader(src,slot,words,unused)
    m = len(words)
    initial = [(x>>m) | ((x & ((1<<m)-1))<<m) for x in target[:46]]
    controls = []
    for _,pos,state in trials:
        _,_,a,b = gates[pos]
        controls.append((state[a],state[b]))
    n = len(controls)
    columns = initial+[full]+[a&b for a,b in controls]
    base = {}
    for j,x in enumerate(columns):
        tag = 1<<(j-47) if j>=47 else 0
        insert(base,(x<<(2*n))|tag)
    assert len(base)==len(columns) and min(base)>2*n

    def coeff(x):
        v = divide(x<<(2*n),base)
        assert v.bit_length()<=n
        return v

    masks = [0]*n
    for j,x in enumerate(target[11:46]):
        v = coeff(x)
        while v:
            bit = v & -v
            masks[bit.bit_length()-1] |= 1<<j
            v ^= bit
    tests = list(groups(masks))
    if not tests:
        return dict(slot=slot,groups=0)
    firsts = set(columns)
    firsts.update(x for pair in controls for x in pair)
    if focus is not None:
        assert focus in tests
        tests = [focus]
        combinations = {0}
        for idx in focus:
            for x in controls[idx]:
                combinations.update({a^x for a in combinations})
        firsts.update(combinations)
    library = []
    for a in sorted(firsts):
        pairs = relations(a,columns,base,n)
        support = 0
        for v in pairs:
            support |= v
        library.append((coeff(a),support & ((1<<n)-1),pairs))
    result = dict(slot=slot,groups=len(tests),controls=len(library),histogram={},matches=[])
    for group in tests:
        rank = closure(library,sum(1<<i for i in group),n)
        key = f"{len(group)}:{rank}"
        result["histogram"][key] = result["histogram"].get(key,0)+1
        if rank==len(group)-1:
            result["matches"].append(group)
    return result


if __name__ == "__main__":
    with zipfile.ZipFile(sys.argv[1]) as src:
        params = dict(np.load(io.BytesIO(src.read("dfthcsos/submission.npz"))))
        words = params["angle_words"]
        unused = unused_angles(words,params["tree_edges"])
        if sys.argv[2:] == ["focus"]:
            print(json.dumps(scan(src,13,words,unused,(66,78,87,128))))
        else:
            for slot in (list(map(int,sys.argv[2:])) or range(15)):
                print(json.dumps(scan(src,slot,words,unused)),flush=True)
