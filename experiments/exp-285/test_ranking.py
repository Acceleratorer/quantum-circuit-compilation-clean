"""Independent dense checks for the cheap norm term and curvature enclosure."""
import numpy as np
from ranking import priorities


def main():
    rng = np.random.default_rng(285)
    for _ in range(10):
        residual = rng.normal(size=(9, 9))
        residual = (residual + residual.T) / 2
        b, d = rng.normal(size=(2, 9, 12))
        gamma = rng.random(12)
        linear, approximate, lower, upper = priorities(residual, b, d, gamma, residual @ b)
        for k in range(12):
            delta = np.outer(b[:, k], d[:, k]) + np.outer(d[:, k], b[:, k]) + gamma[k] * np.outer(d[:, k], d[:, k])
            norm2 = np.sum(delta * delta)
            np.testing.assert_allclose(approximate[k] - linear[k], norm2, atol=1e-10, rtol=1e-10)
            direct = np.sum((residual + delta) ** 2) - np.sum(residual ** 2)
            assert lower[k] - 1e-9 <= direct <= upper[k] + 1e-9
    print('PASS:120 dense perturbation norms and curvature enclosures')


if __name__ == '__main__':
    main()
