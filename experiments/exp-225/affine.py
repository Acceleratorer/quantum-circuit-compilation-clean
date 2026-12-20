"""Packed basis-state screen for cheaper gates in exp-208 InvSqrt."""
import io
import hashlib
import json
import re
import sys
import zipfile
from itertools import combinations
import kickmix as km
import numpy as np


def load(archive):
    with zipfile.ZipFile(archive) as z:
        buf = io.BytesIO()
        raw = z.read("invsqrt.kmb")
        assert hashlib.sha256(raw).hexdigest().startswith("25090d7b")
        km.Circuit.from_file(io.BytesIO(raw),format="kmb").to_file(buf,format="kmx")
    return buf.getvalue().decode().splitlines()


def solve(features,target,mask):
    basis = {}
    for i,x in enumerate(features):
        y = 1<<i
        x &= mask
        while x and x.bit_length() in basis:
            a,b = basis[x.bit_length()]
            x ^= a
            y ^= b
        if x:
            basis[x.bit_length()] = x,y
    y = 0
    x = target & mask
    while x:
        if x.bit_length() not in basis:
            return None
        a,b = basis[x.bit_length()]
        x ^= a
        y ^= b
    return [i for i in range(len(features)) if y>>i&1]


def simulate(lines,xs,rng,measurements=None):
    full = (1<<len(xs))-1
    q = [int.from_bytes(np.packbits(xs>>i&1,bitorder="little"),"little") for i in range(22)]+[0]*14
    init = q.copy()
    bits = [0]*3000
    stack = [full]
    for idx,line in enumerate(lines):
        op = line.split()[0]
        if op in ("REGISTER","APPEND_TO_REGISTER","Z","CZ","NEG","Z_POW"):
            continue
        w = list(map(int,re.findall(r"q(\d+)",line)))
        b = list(map(int,re.findall(r"b(\d+)",line)))
        mask = stack[-1]
        if " if " in line:
            mask &= bits[b[-1]]
        if op=="PUSH_CONDITION":
            stack.append(mask)
        elif op=="POP_CONDITION":
            stack.pop()
        elif op=="BIT_INVERT":
            bits[b[0]] ^= mask
        elif op=="HMR":
            outcome = measurements[idx] if measurements is not None else int.from_bytes(rng.bytes(len(xs)//8),"little")
            bits[b[0]] = (bits[b[0]] & ~mask) | (outcome & mask)
            q[w[0]] &= ~mask
        elif op=="X":
            q[w[0]] ^= mask
        elif op=="CX":
            q[w[1]] ^= q[w[0]] & mask
        elif op=="SWAP":
            a,c = w
            delta = (q[a]^q[c]) & mask
            q[a] ^= delta
            q[c] ^= delta
        elif op in ("CCX","CCZ","CSWAP"):
            a,h,c = w
            value = q[a] & (q[h]^q[c] if op=="CSWAP" else q[h])
            if op=="CCZ":
                value &= q[c]
            yield idx,op,w,q,full,mask,value
            if op!="CCZ":
                q[c] ^= value & mask
                if op=="CSWAP":
                    q[h] ^= value & mask
        else:
            raise ValueError(line)
    assert init==q and len(stack)==1


def scan(lines,n):
    assert n >= 16 and n % 16 == 0
    rng = np.random.default_rng(225)
    xs = np.concatenate([rng.integers(4**j,min(4**(j+1),3133453),n//16) for j in range(11)]
                        +[np.arange(1,n//8+1),rng.integers(1,3133453,3*n//16)])
    hits = {}
    inactive = []
    counts = {}
    for idx,op,w,q,full,mask,value in simulate(lines,xs,rng):
        counts[op] = counts.get(op,0)+1
        if not mask:
            inactive.append(idx)
            continue
        signals = [full]+q
        if op=="CCZ":
            signals += [x&y for x,y in combinations(q,2)]
        else:
            signals[1+w[-1]] = 0
            if op=="CSWAP":
                signals[1+w[1]] ^= q[w[-1]]
        match = solve(signals,value,mask)
        if match is not None:
            hits[idx] = [lines[idx],mask.bit_count(),match]
    return dict(samples=n,counts=counts,hits=hits,inactive=inactive)


if __name__=="__main__":
    print(json.dumps(scan(load(sys.argv[1]),int(sys.argv[2]))))
