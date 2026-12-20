"""Check rank transitions against direct elimination and the four block bounds."""
from search import *


def check(archive):
    rng = random.Random(222)
    for _ in range(100):
        n = rng.randint(1,6)
        a,b = [[rng.randrange(64) for _ in range(n)] for _ in range(2)]
        out,valid = options(a,b)
        d = rank(x^y for x,y in zip(a,b))
        for _ in range(100):
            u,v = rng.randrange(1,64),rng.randrange(1,64)
            if (u&v).bit_count()%2:
                continue
            after = rank(x^y^(u if (x&v).bit_count()%2 else 0) for x,y in zip(a,b))
            if u in out:
                expected = d - int(bool(valid>>v&1) and (out[u]&v).bit_count()%2)
            else:
                expected = d + int(not (valid>>v&1))
            assert after==expected
    V = load(archive)
    results = []
    for bits in range(1,8):
        mask = (3 if bits&1 else 0)|(60 if bits&2 else 0)|(960 if bits&4 else 0)
        d = distances([[x&mask for x in t] for t in V])
        fit = milp(np.ones(len(cp)),integrality=1,constraints=LinearConstraint(matrix,d,np.inf))
        assert fit.success and abs(fit.fun-fit.mip_dual_bound)<1e-6
        results.append(round(fit.fun))
    assert results==[3,4,7,7,10,11,13]
    print(results)


if __name__=="__main__":
    check(sys.argv[1])
