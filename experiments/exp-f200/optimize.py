from pathlib import Path
import sys
from importlib import import_module

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1]), str(HERE.parent/'exp-f198')]
prior = import_module('experiments.exp-f198.build')
p, base = prior.prev, prior.base


def analyze(rows):
    gates, out = p.parse(rows)
    full, _ = p.evaluate(gates, out, 82)
    partial, state = p.evaluate(gates, out, 77)
    delta = [x ^ y for x,y in zip(full,partial)]
    keep = (1<<124)-1
    outputs = [p.substitute(v) for v in out]
    products = [(p.substitute(a)&keep, p.substitute(b)&keep,
                 sum((v>>(47+j)&1)<<i for i,v in enumerate(outputs)))
                for j,(_,a,b,_) in enumerate(gates[82:],82)]
    return state, delta, outputs, products


def kernel(rows):
    basis, null = {}, []
    for j,r in enumerate(rows):
        x = p.insert(basis,r,1<<j)
        if x is not None:
            null.append(x)
    return null


def xor_sum(values, mask):
    x = 0
    for j in base.set_bits(mask):
        x ^= values[j]
    return x


def plan(state, delta, outputs, products):
    import random
    rng = random.Random(200)
    low_forms = {1:0, 2:1, 4:2, 8:3, 3:17, 5:24, 6:31, 9:38, 10:45,
                 12:47, 7:48, 11:49, 13:50, 14:51, 15:52}
    for lo in range(16):
        rows = [p.compress(v,lo) for v in delta]
        if not any(rows):
            continue
        low = sum(1<<idx for mask,idx in low_forms.items() if mask & lo == lo)
        indicator = xor_sum(state,low)
        assert indicator == sum(1<<x for x in range(lo,p.m.N,16))
        # Any product already confined to this slice is a free linear output.
        free = {low: p.compress(indicator,lo)}
        for i,x in enumerate(state[:124]):
            if x and not x & ~indicator:
                free[1<<i] = p.compress(x,lo)
        basis = {}
        for mask,r in free.items():
            p.insert(basis,r,mask)

        def reduce_row(r):
            mask = 0
            for j in sorted(basis,reverse=True):
                if r>>(j-1)&1:
                    r ^= basis[j][0]
                    mask ^= basis[j][1]
            return r,mask

        reduced = [reduce_row(v)[0] for v in rows]
        null = kernel(reduced)
        cols = []
        for j,(a,b,v) in enumerate(products):
            if any((w&v).bit_count()%2 for w in null):
                continue
            for t,control in enumerate([b,a]):
                value = p.compress(xor_sum(state,control),lo)
                cols.append((2*j+t,reduce_row(value)[0],v))
        # The quadratic cross term equals the indicator and vanishes modulo free.
        best = 0
        width = len(range(lo,p.m.N,16))
        for count in range(min(4,len(cols)//(width-len(basis))+1),0,-1):
            for trial in range(12):
                ws = [rng.getrandbits(35) for _ in range(count)]
                rhs = [xor_sum(reduced,w) for w in ws]
                if kernel(rhs):
                    continue
                pivots = {}
                for bit,x,v in cols:
                    column = sum(x<<(width*i) for i,w in enumerate(ws) if (w&v).bit_count()%2)
                    p.insert(pivots,column,1<<bit)
                best = p.insert(pivots,sum(x<<(width*i) for i,x in enumerate(rhs)))
                if best:
                    break
            if best:
                break
        for j,(a,b,v) in enumerate(products):
            u = a ^ (low if best and best>>(2*j)&1 else 0)
            t = b ^ (low if best and best>>(2*j+1)&1 else 0)
            if (a,b)==(u,t):
                continue
            products[j] = u,t,v
            diff = ((xor_sum(state,a)&xor_sum(state,b)) ^
                    (xor_sum(state,u)&xor_sum(state,t)))
            assert not diff & ~indicator
            for i in base.set_bits(v):
                delta[i] ^= diff
        for i,x in enumerate(delta):
            _,mask = reduce_row(p.compress(x,lo))
            outputs[i] ^= mask
            delta[i] ^= xor_sum(state,mask)
