"""The PSD rank relaxation includes negative eigenvalue error and rank tails."""
import math
import numpy as np
from rank_shapes import rank_error

eigenvalues=np.array([-3.,0.,2.,4.])
assert math.isclose(rank_error(eigenvalues,0),math.sqrt(29))
assert math.isclose(rank_error(eigenvalues,1),math.sqrt(13))
assert rank_error(eigenvalues,2)==3.
assert rank_error(eigenvalues,4)==3.
# A rotated realization gives the same best rank1 PSD residual.
q,_=np.linalg.qr(np.random.default_rng(314).normal(size=(4,4)))
target=q@np.diag(eigenvalues)@q.T
approx=4*np.outer(q[:,-1],q[:,-1])
assert math.isclose(np.linalg.norm(target-approx),rank_error(eigenvalues,1),abs_tol=1e-12)
print('PASS: indefinite spectrum, rank truncation and independent rotated-matrix residual')
