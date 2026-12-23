"""Check physical invariance and gradient scaling under changed raw radii."""
import numpy as np
from compare import Model,row_radii


def check():
    rng = np.random.default_rng(246)
    for _ in range(12):
        source = rng.normal(size=(4,10))
        model = Model(source.T@source,4,(2,3,2),weight_scale=1.7)
        u = rng.normal(size=(2,3,4))
        u /= np.linalg.norm(u,axis=-1,keepdims=True)
        w = rng.normal(size=(2,3,2))*np.array([.05,.5,2.])[None,:,None]
        radii = row_radii(w)
        a,b = model.pack(u,w),model.pack(radii*u,w)
        fa,ga = model.evaluate(a)
        fb,gb = model.evaluate(b)
        np.testing.assert_allclose(fa,fb,atol=1e-10)
        np.testing.assert_allclose(model.direct_error(a),model.direct_error(b),atol=1e-10)
        np.testing.assert_allclose(gb[:model.n_u].reshape(u.shape)*radii,
                                   ga[:model.n_u].reshape(u.shape),atol=1e-10)
        np.testing.assert_allclose(gb[model.n_u:],ga[model.n_u:],atol=1e-10)
        for j in range(len(b)):
            delta = np.zeros_like(b)
            delta[j] = 1e-5
            numerical = (model.evaluate(b+delta)[0]-model.evaluate(b-delta)[0])/2e-5
            np.testing.assert_allclose(gb[j],numerical,rtol=2e-6,atol=1e-7)
    np.testing.assert_array_equal(row_radii(np.zeros((2,3,2))),np.ones((2,3,1)))
    print('PASS: 12 physical/gradient invariance cases, 432 finite differences, zero weights')


if __name__=='__main__': check()
