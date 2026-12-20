"""Independent enumeration of small simultaneous linear completions."""
from itertools import product
from random import Random
from extend import consistent, pairs
from search import span


def brute(V,gap,width):
    checks = [(i,j,span(a^b for a,b in zip(V[i],V[j]))) for (i,j),g in zip(pairs,gap) if not g]
    for k in range(width):
        choices = [[row[k]] if k<len(row) else range(1<<width) for row in V]
        if not any(all((xs[i]^xs[j]) in d for i,j,d in checks) for xs in product(*choices)):
            return False
    return True


def test_extensions():
    rng = Random(223)
    positives = 0
    for _ in range(500):
        width = 3
        V = []
        for i in range(11):
            row = []
            for _ in range(min(width,i+1)):
                row.append(rng.choice(sorted(set(range(8))-span(row))))
            V.append(row)
        gap = [int(rng.random()>0.25) for p in pairs]
        expected = brute(V,gap,width)
        assert consistent(V,gap,width)==expected
        positives += int(expected)
    assert 0<positives<500
    print(positives,500-positives)


if __name__=="__main__":
    test_extensions()
