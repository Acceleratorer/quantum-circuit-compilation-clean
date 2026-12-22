"""Independent dense block objectives, including rank-deficient dictionaries."""
import numpy as np
from covariance import coordinates, block_update, recover


def main():
    rng = np.random.default_rng(289)
    for case in range(20):
        dictionaries = [rng.normal(size=(8, 3)) for _ in range(3)]
        if case % 2:
            dictionaries[1][:, 2] = dictionaries[1][:, 0]
        weights = rng.normal(size=(3, 3, 2))
        target = rng.normal(size=(8, 8))
        target = (target + target.T) / 2
        q, gram, rhs, cov, inverses, ranks, _ = coordinates(dictionaries, weights, target)
        def tensor(h):
            return sum(q[g] @ h[g] @ q[g].T for g in range(3))
        before = np.linalg.norm(tensor(cov) - target)
        for g in range(3):
            projected = q[g].T @ (target - sum(q[h] @ cov[h] @ q[h].T for h in range(3) if h != g)) @ q[g]
            local = block_update(cov, gram, rhs, ranks, 2, g)
            np.testing.assert_allclose(local, projected[:ranks[g], :ranks[g]], atol=1e-10)
            after = np.linalg.norm(tensor(cov) - target)
            assert after <= before + 1e-10
            before = after
            assert np.linalg.matrix_rank(cov[g], tol=1e-9) <= 2
            assert np.linalg.eigvalsh(cov[g]).min() >= -1e-9
        recovered = recover(cov, inverses, ranks, 2)
        direct = sum((dictionaries[g] @ recovered[g]) @ (dictionaries[g] @ recovered[g]).T for g in range(3))
        np.testing.assert_allclose(direct, tensor(cov), atol=1e-9)
    print('PASS:60 direct block descents, rank/PSD limits and singular-dictionary coefficient recovery')


if __name__ == '__main__':
    main()
