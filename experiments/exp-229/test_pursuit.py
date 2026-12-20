"""Compare each pursuit choice with direct least-squares residuals."""
import numpy as np
from spectral import pursue


def check():
    rng = np.random.default_rng(229)
    for _ in range(25):
        pool = rng.normal(size=(12,20))
        pool /= np.linalg.norm(pool,axis=0)
        target = rng.normal(size=(12,3))
        selected,residue = pursue(pool,target,5)
        chosen = []
        for actual in selected:
            scores = []
            for k in range(pool.shape[1]):
                if k in chosen:
                    scores.append(np.inf)
                    continue
                a = pool[:,chosen+[k]]
                delta = target-a@np.linalg.lstsq(a,target,rcond=None)[0]
                scores.append(float((delta*delta).sum()))
            assert int(actual)==int(np.argmin(scores))
            chosen.append(int(actual))
        np.testing.assert_allclose(residue,min(scores),atol=1e-10)


if __name__=='__main__':
    check()
