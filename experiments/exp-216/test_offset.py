import numpy as np
from offset import objective


def test_gradient():
    rng = np.random.default_rng(216)
    q = np.eye(8) + rng.normal(scale=0.02, size=(8,8))
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    x = rng.normal(scale=0.1, size=(10,8,8))
    x = (x+x.transpose(0,2,1))/2
    f = objective(q, np.diag(np.arange(8.)), x.reshape(10,-1))
    z = rng.normal(scale=0.1, size=10)
    step = 1e-5
    numeric = [(f(z+d)[0]-f(z-d)[0])/(2*step) for d in step*np.eye(10)]
    np.testing.assert_allclose(f(z)[1], numeric, atol=1e-8)


if __name__ == "__main__":
    test_gradient()
