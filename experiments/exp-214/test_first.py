"""Compare the algebraic count with explicit rank drops on four wires."""
from random import Random
from first import combine, count_first, dependencies, null
from switch_bounds import rank


def test_small():
    rng = Random(214)
    for _ in range(30):
        edges, pairs = [], []
        for _ in range(rng.randint(1, 3)):
            a, b = ([1 << j for j in range(20)] for _ in range(2))
            for m in (a, b):
                for _ in range(10):
                    i, j = rng.sample(range(4), 2)
                    m[i] ^= m[j]
            diff = [x ^ y for x, y in zip(a, b)]
            dep, basis = dependencies(diff)
            edges.append((list(null(diff)), [combine(a, x) for x in dep], basis, a))
            pairs.append((a, b, rank(diff)))
        expected = 0
        for u in range(1, 16):
            for v in range(1, 16):
                if (u & v).bit_count() % 2:
                    continue
                if all(rank(x ^ y ^ (v if (x & u).bit_count() % 2 else 0)
                            for x, y in zip(a, b)) == r-1 for a, b, r in pairs):
                    expected += 1
        assert count_first(edges) == expected


if __name__ == "__main__":
    test_small()
