"""Overlap assignment margins and derivatives of simple symmetric eigenpairs."""
import numpy as np
from scipy.optimize import linear_sum_assignment


def spectrum(model, h):
    x = model.base - ((h-model.sums) @ model.factors).reshape(model.base.shape)
    e, u = np.linalg.eigh(x)
    overlaps = model.vectors @ u
    assignment = linear_sum_assignment(-abs(overlaps))[1]
    return e, u, overlaps, assignment


def margins(model, h):
    e, u, overlaps, assignment = spectrum(model, h)
    rows = np.arange(len(e))
    gaps = e[None, :] - e[:, None]
    np.fill_diagonal(gaps, np.inf)
    if np.any(gaps == 0):
        raise ValueError('degenerate eigenspace')
    alternatives = set()
    for i, j in enumerate(assignment):
        cost = -abs(overlaps)
        cost[i, j] = np.inf
        alternatives.add(tuple(linear_sum_assignment(cost)[1]))
    results = []
    for other in sorted(alternatives):
        coeff = np.zeros_like(overlaps)
        coeff[rows, assignment] = 1
        coeff[rows, other] -= 1
        margin = np.sum(coeff * abs(overlaps))
        du = model.vectors.T @ (coeff * np.sign(overlaps))
        kernel = u @ ((u.T @ du) / gaps) @ u.T
        grad = -model.factors @ kernel.ravel()
        results.append((margin, grad))
    return np.array([m for m, g in results]), np.stack([g for m, g in results])
