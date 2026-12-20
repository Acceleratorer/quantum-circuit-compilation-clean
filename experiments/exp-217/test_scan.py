import numpy as np
from scan import change


def test_rank_update():
    rng = np.random.default_rng(217)
    for _ in range(100):
        x = rng.normal(size=(6,12))
        target = rng.normal(size=(12,12))
        target += target.T
        r = target-x.T@x
        d = rng.normal(size=12)
        weight = rng.normal(size=6)
        y = weight@x
        update = x + np.outer(weight,d)
        exact = np.linalg.norm(target-update.T@update)**2 - np.linalg.norm(r)**2
        predicted = change(d@d,y@y,d@y,weight@weight,d@r@y,d@r@d)
        np.testing.assert_allclose(predicted,exact,atol=1e-10,rtol=1e-12)


if __name__ == "__main__":
    test_rank_update()
