"""Joint column rotations via minimum-norm projected L1 subgradients."""
import numpy as np
from scipy.optimize import minimize

from .rotations import objective


def direction(w):
    scale = np.abs(w).sum(axis=0) / 2
    g = np.sign(w) * scale
    zero = w == 0
    bounds = np.broadcast_to(scale, w.shape)[zero]

    def loss(z):
        g[zero] = z
        a = w.T @ g
        skew = (a - a.T) / 2
        return np.sum(skew**2) / 2, (w @ skew)[zero]

    if bounds.size:
        fit = minimize(loss, np.zeros_like(bounds), jac=True, method='L-BFGS-B',
                       bounds=list(zip(-bounds, bounds)),
                       options=dict(ftol=1e-20, gtol=1e-12, maxiter=5000))
        loss(fit.x)
    a = w.T @ g
    d = (a.T - a) / 2
    norm = np.linalg.norm(d)
    if norm:
        d /= norm
    v = w @ d
    derivative = np.sum(np.where(zero, abs(v), np.sign(w)*v) * scale)
    return d, float(derivative), float(norm)


def descend(block):
    d, slope, residual = direction(block)
    result = dict(derivative=slope, residual=residual, step=0., gain=0.)
    best = block
    if slope < -1e-10:
        eye = np.eye(len(d))
        for i in range(40):
            step = 0.5**i
            matrix = np.linalg.solve(eye - step*d/2, eye + step*d/2)
            proposal = block @ matrix
            gain = objective(block) - objective(proposal)
            if gain > result['gain']:
                best = proposal
                result.update(step=step, gain=gain)
    return best, result


def joint(weights):
    blocks, history = zip(*(descend(w) for w in weights))
    return np.stack(blocks), list(history)
