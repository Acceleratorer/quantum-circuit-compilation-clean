"""Optimize the expected cost of clearing the exp-208 magnitude flags."""
from functools import lru_cache
import json

# Truth values on magnitude classes 0..4 and 7, normalized by F6,F7.
# F_j denotes [x < 4**j]. The always available F6 restricts to 31.
flags = (1,3,7,15,31,32)
start = (31^1,7,32^15^3)


def extend(s,a):
    return tuple(sorted(s+tuple(x^a for x in s)))


@lru_cache(None)
def options(s):
    # Every nonzero linear functional on the subspace defines a possible
    # measurement. Keep its kernel and measure a complementary basis wire.
    cuts = {}
    for mask in range(1,64):
        t = tuple(x for x in s if not (x&mask).bit_count()%2)
        if t != s and t not in cuts:
            cuts[t] = next(x for x in s if x not in t)
    products = {}
    for a in s:
        for b in s+(31,):
            if a&b not in s:
                products.setdefault(extend(s,a&b),(a,b))
    free = s
    for a,b in products.values():
        if a&b not in free:
            free = extend(free,a&b)
    # Cost to phase F_j directly from a retained higher threshold:
    # each extra zero pair costs two ANDs and the last pair one CCZ.
    costs = []
    for j,f in enumerate(flags[:5]):
        k = next(k for k in range(j,6) if k==5 or flags[k] in s)
        costs.append((f,max(0,2*(k-j)-1)))
    costs.append((32,1))
    return cuts,products,free,costs


@lru_cache(None)
def prices(s):
    _,_,free,costs = options(s)
    price = [0 if d in free else 100 for d in range(64)]
    # If a lower threshold is phased, all intermediate thresholds on
    # that path are available for free Z corrections before erasure.
    for j,(f,c) in enumerate(costs):
        if not c:
            continue
        variants = [f]
        for off in range(1,(c+1)//2):
            variants += [v^flags[j+off] for v in variants]
        price = [min(p,c+min(price[d^v] for v in variants)) for d,p in enumerate(price)]
    return price


policy = {}


@lru_cache(None)
def solve(s,budget):
    # Stop by directly correcting phase debt, then clearing F6,F7,F9.
    # When F8 is absent its debt can share the computation for F7.
    p = prices(s)
    if s==(0,):
        return tuple(2.5+min(p[d],p[d^32]+0.5) for d in range(64))
    if s==(0,32):
        return tuple(2+p[d] for d in range(64))
    cuts,products,free,_ = options(s)
    moves = []
    for t,a in cuts.items():
        child = solve(t,budget)
        moves.append((('measure',a,t),[(child[d]+child[d^a])/2 for d in range(64)]))
    if budget:
        for t,ab in products.items():
            child = solve(t,budget-1)
            moves.append((('and',ab,t),[1+c for c in child]))
    # All debts are equivalent up to a free linear or quadratic phase.
    best = [min((values[d],i) for i,(_,values) in enumerate(moves)) for d in range(64)]
    by_class = {}
    for e in range(64):
        key = min(e^f for f in free)
        if key not in by_class or best[e] < best[by_class[key]]:
            by_class[key] = e
    reps = list(by_class.values())
    result = []
    for d in range(64):
        cost,e = min((p[d^e]+best[e][0],e) for e in reps)
        result.append(cost)
        if d==0:
            policy[s,budget] = (d^e,moves[best[e][1]][0])
    return tuple(result)


if __name__ == "__main__":
    s = (0,)
    for a in start:
        s = extend(s,a)
    for budget in range(4):
        print(json.dumps(dict(extra_ands=budget,cost=solve(s,budget)[0],
                              first=policy[s,budget],states=solve.cache_info().currsize)),flush=True)
