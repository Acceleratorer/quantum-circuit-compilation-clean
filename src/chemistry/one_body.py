"""One-body part of the chemistry objective in native H2_I coordinates."""
import numpy as np
from scipy.optimize import linear_sum_assignment


class OneBody:
    def __init__(self, base, factors, vectors, sums, norms, gap_offset):
        self.base = base
        self.factors = factors.reshape(-1, base.size)
        self.vectors = vectors
        self.sums = sums.ravel()
        self.norms = norms.ravel()
        self.offset = gap_offset

    def evaluate(self, h):
        native = h - self.sums
        matrix = self.base - (native @ self.factors).reshape(self.base.shape)
        e, u = np.linalg.eigh(matrix)
        rows, indices = linear_sum_assignment(-abs(self.vectors @ u))
        v = self.vectors[rows[np.argsort(indices)]]
        diff = (v.T * e) @ v - matrix
        sign = np.sign(e)
        scale = self.norms + abs(h)
        lam = abs(e).sum() + scale @ scale / 4
        gap = self.offset + (abs(e) - e).sum() + native @ native / 2
        err = np.sum(diff**2)
        weights = np.sum((v @ diff) * v, axis=1)
        gradients = np.stack([(u*sign) @ u.T, (u*(sign-1)) @ u.T,
                              2*((u*weights) @ u.T - diff)])
        dl, dg, de = -gradients.reshape(3, -1) @ self.factors.T
        dl += np.sign(h) * scale / 2
        dg += native
        return np.array([gap*(2*lam-gap), gap, err]), np.stack([
            2*(gap*dl + (lam-gap)*dg), dg, de])
