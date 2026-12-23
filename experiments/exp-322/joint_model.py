"""Normalized grouped tensor model for a benign continuous Chemistry gate."""
import numpy as np


class JointModel:
    def __init__(self, target, groups, bases, ensembles, orbitals):
        self.R, self.B, self.C, self.N = groups, bases, ensembles, orbitals
        self.i, self.j = np.tril_indices(orbitals)
        self.scale = np.where(self.i == self.j, 1., np.sqrt(2.))
        self.K = len(self.i)
        self.target = np.asarray(target, dtype=np.float64)
        if self.target.shape != (self.K, self.K) or not np.allclose(self.target, self.target.T, atol=1e-12, rtol=0):
            raise ValueError('Target must be symmetric in the packed pair basis')
        self.weight_count = groups*ensembles*bases

    def pack(self, weights, raw_vectors):
        assert weights.shape == (self.R, self.C, self.B)
        assert raw_vectors.shape == (self.R, self.B, self.N)
        return np.r_[weights.ravel(), raw_vectors.ravel()]

    def decode(self, parameters):
        weights = parameters[:self.weight_count].reshape(self.R, self.C, self.B)
        raw = parameters[self.weight_count:].reshape(self.R, self.B, self.N)
        norms = np.linalg.norm(raw, axis=-1, keepdims=True)
        if np.any(norms <= 1e-12):
            raise ValueError('A raw vector has zero or numerically singular norm')
        return weights, raw/norms, norms

    def forward(self, parameters):
        weights, vectors, norms = self.decode(parameters)
        phi = vectors[..., self.i]*vectors[..., self.j]*self.scale
        x = np.matmul(weights, phi).reshape(self.R*self.C, self.K)
        return weights, vectors, norms, phi, x

    def value_gradient(self, parameters):
        weights, vectors, norms, phi, x = self.forward(parameters)
        residual = x.T@x-self.target
        value = .5*float(np.sum(residual*residual))
        gx = (2*x@residual).reshape(self.R, self.C, self.K)
        gw = np.matmul(gx, phi.swapaxes(-1,-2))
        gphi = np.matmul(weights.swapaxes(-1,-2), gx)
        lower = np.zeros((self.R, self.B, self.N, self.N))
        lower[..., self.i, self.j] = gphi*self.scale
        gu = np.matmul(lower+lower.swapaxes(-1,-2), vectors[...,None])[...,0]
        graw = (gu-vectors*np.sum(gu*vectors,axis=-1,keepdims=True))/norms
        return value, self.pack(gw, graw)


def truncate_ensembles(weights, raw_vectors, keep):
    """Rotate each physical X block and discard its smallest Gram directions."""
    groups, old_c, bases = weights.shape
    if not 1 <= keep <= old_c:
        raise ValueError('Requested ensemble count is outside the source range')
    n = raw_vectors.shape[-1]
    model = JointModel(np.zeros((n*(n+1)//2,)*2), groups, bases, old_c, n)
    x = model.forward(model.pack(weights, raw_vectors))[-1].reshape(groups,old_c,-1)
    result = []
    for group in range(groups):
        _, rotation = np.linalg.eigh(x[group]@x[group].T)
        result.append(rotation[:,-keep:].T@weights[group])
    return np.asarray(result)
