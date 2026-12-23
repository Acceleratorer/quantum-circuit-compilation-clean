"""Price alternative incoming magnitude encodings and replay the original cost."""
from collections import Counter
from itertools import combinations, product
import io
import json
import sys
import zipfile
import hashlib
import re

import kickmix as km
from tail import start,extend,solve


def incoming():
    seen = set()
    for a,b in combinations(range(1,32),2):
        pair = extend((0,a),b)
        for c in range(32,64):
            s = extend(pair,c)
            if s in seen:
                continue
            seen.add(s)
            codes = {tuple((x>>j)&1 for x in (a,b,c)) for j in range(5)}
            if len(codes)==5 and (0,0,0) not in codes:
                yield s


def routing(lines):
    # Discard the independent F6,F7,F9,F10 flags in the quotient.
    q = [0]*36
    q[31],q[29],q[28] = start
    cuts = (0,)
    for line in reversed(lines[34746:35327]):
        op = line.split()[0]
        wires = list(map(int,re.findall(r"q(\d+)",line)))
        if op=="CX":
            a,b = wires
            q[b] ^= q[a]
        elif op=="SWAP":
            a,b = wires
            q[a],q[b] = q[b],q[a]
        elif op=="CSWAP":
            a,b,c = wires
            assert q[b]==q[c]==0
            if q[a] not in cuts:
                cuts = extend(cuts,q[a])
        else:
            assert op in ("CZ","Z")
    return cuts


def original(archive):
    with zipfile.ZipFile(archive) as z:
        raw = z.read("invsqrt.kmb")
    assert hashlib.sha256(raw).hexdigest().startswith("25090d7b")
    buf = io.BytesIO()
    km.Circuit.from_file(io.BytesIO(raw),format="kmb").to_file(buf,format="kmx")
    lines = buf.getvalue().decode().splitlines()
    cuts = routing(lines)
    lines = lines[35327:]
    assert lines[0]=="HMR q31 b2310"
    bits = sorted({s.split()[-1] for s in lines if " if " in s})
    hist = Counter()
    for values in product((0,1),repeat=len(bits)):
        env = dict(zip(bits,values))
        stack = [True]
        cost = 0
        for line in lines:
            op,*args = line.split()
            if op=="POP_CONDITION":
                stack.pop()
            elif op=="PUSH_CONDITION":
                stack.append(stack[-1] and env[args[-1]])
            elif stack[-1]:
                if op=="BIT_INVERT":
                    env[args[0]] ^= 1
                if op in ("CCX","CCZ","CSWAP") and ("if" not in args or env[args[-1]]):
                    cost += 1
        assert len(stack)==1
        hist[cost] += 1
    return hist,sum(k*v for k,v in hist.items())/sum(hist.values()),cuts


if __name__=="__main__":
    hist,mean,cuts = original(sys.argv[1])
    s = (0,)
    for a in start:
        s = extend(s,a)
    costs = [solve(s,k)[0] for k in range(4)]
    assert costs[-1]==mean
    prices = sorted((solve(t,3)[0],t) for t in incoming())
    assert (mean,s) in prices
    compatible = [(v,t) for v,t in prices if set(cuts)<=set(t)]
    assert (mean,s) in compatible
    print(json.dumps(dict(mean=mean,histogram=hist,parent=costs,
                          cuts=cuts,compatible=len(compatible),best_compatible=compatible[0],
                          encodings=len(prices),best=prices[:5],
                          cheaper=sum(cost<mean for cost,_ in prices)),indent=2))
