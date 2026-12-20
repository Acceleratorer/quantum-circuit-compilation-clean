from random import Random
from chain import intersection, near_possible, possible


def span(columns):
    out = [0]
    for x in columns:
        out += [v^x for v in out]
    return out


def test_small():
    rng = Random(218)
    for _ in range(200):
        n = 8
        columns = [rng.randrange(1<<n) for _ in range(7)]
        mask = rng.randrange(1<<n)
        values = span(columns)
        assert set(span(intersection(columns,mask))) == {x for x in values if not x & ~mask}
        targets = rng.choices(values,k=3)
        trimmed = [x & ~mask for x in columns]
        one,two = near_possible(trimmed,mask,n,targets)
        for distance in range(3):
            for j in range(len(columns)):
                expected = all(any(not i>>j&1 and ((x^t)&~mask).bit_count() <= distance
                                   for i,x in enumerate(values)) for t in targets)
                actual = (one if distance==1 else two) >> j & 1
                if distance == 0:
                    actual = all(possible(trimmed,t & ~mask)>>j & 1 for t in targets)
                assert expected == actual


if __name__ == "__main__":
    test_small()
