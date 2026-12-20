import numpy as np
from rotation import best_pair
from joint import direction


def test_angles():
    rng = np.random.default_rng(215)
    for _ in range(20):
        x = rng.normal(size=(12, 6))
        x[rng.random(x.shape) < 0.25] = 0
        gains = []
        for a,b in zip(*np.triu_indices(6,1)):
            u,v = x[:,a], x[:,b]
            t = np.arctan2(v,u)[:,None] % (np.pi/2)
            c,s = np.cos(t),np.sin(t)
            gains.append((np.abs(c*u+s*v).sum(1)**2 + np.abs(c*v-s*u).sum(1)**2
                          - np.abs(u).sum()**2 - np.abs(v).sum()**2).min())
        delta, _, _ = best_pair(x)
        np.testing.assert_allclose(delta, min(gains), atol=1e-10)
        value,h = direction(x)
        dx = x @ h
        slope = np.where(x == 0, np.abs(dx), np.sign(x)*dx).sum(0)
        np.testing.assert_allclose(value, np.abs(x).sum(0) @ slope, atol=1e-8)


if __name__ == "__main__":
    test_angles()
