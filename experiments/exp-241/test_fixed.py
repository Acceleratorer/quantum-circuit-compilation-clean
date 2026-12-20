"""Check anchored objective and factor gradients against dense reconstruction."""
import numpy as np
from fixed import Model


def check():
    rng = np.random.default_rng(241)
    blocks = np.array([np.linalg.qr(rng.normal(size=(11,4)))[0].T for _ in range(3)])
    gram = np.array([[a@b.T for b in blocks] for a in blocks])
    a = rng.normal(size=(11,11))
    target = a+a.T
    rhs = blocks@target@blocks.transpose(0,2,1)
    initial = rng.normal(size=(3,4,2))
    def direct(y):
        u = y.reshape(initial.shape)
        predicted = np.sum(blocks.transpose(0,2,1)@(u@u.transpose(0,2,1))@blocks,axis=0)
        return np.linalg.norm(predicted-target)**2/4
    model = Model(gram,rhs,initial,np.sqrt(4*direct(initial.ravel())))
    for scale in (0.,1e-4,0.2):
        y = (initial+scale*rng.normal(size=initial.shape)).ravel()
        value,gradient = model.evaluate(y)
        np.testing.assert_allclose(value,direct(y),rtol=1e-12,atol=1e-10)
        for k in range(len(y)):
            delta = np.zeros_like(y)
            delta[k] = 1e-5
            numerical = (direct(y+delta)-direct(y-delta))/(2e-5)
            np.testing.assert_allclose(gradient[k],numerical,rtol=1e-7,atol=1e-7)
    print('PASS: 3 objective comparisons, 72 finite-difference derivatives')


if __name__=='__main__': check()
