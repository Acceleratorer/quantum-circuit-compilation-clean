"""Refit identity offsets for fixed weights using eigenvalue derivatives."""
import io
import json
import sys
import zipfile
from dataclasses import replace

import numpy as np
from scipy.optimize import linear_sum_assignment, minimize


def objective(q, base, x):
    def loss(z):
        h = base - (z @ x).reshape(base.shape)
        d, u = np.linalg.eigh(h)
        rows, cols = linear_sum_assignment(-abs(q @ u))
        v = q[rows[np.argsort(cols)]]
        diff = h - (v.T * d) @ v
        response = ((v @ diff)*v).sum(1)
        grad = diff - (u * response) @ u.T
        return (diff**2).sum()/2, -(x @ grad.ravel())
    return loss


def run(archive, verifier_dir, path):
    sys.path.insert(0, verifier_dir)
    import verify
    from scoreinfra.dfthc_math import reconstruct_u_vectors, reconstruct_x
    with zipfile.ZipFile(archive) as source:
        p = dict(np.load(io.BytesIO(source.read("dfthcsos/submission.npz"))))
    inputs = verify.load_inputs(p)
    weights = np.load(path)
    w = weights["W"]
    vec = reconstruct_u_vectors(p["angle_words"]/64, p["tree_edges"])
    vec /= np.linalg.norm(vec, axis=1, keepdims=True)
    ref = inputs.ref
    base = (ref["oei"] - 0.5*np.einsum("prrq->pq",ref["tei"])
            - 0.5*ref["electrons"]*inputs.S + inputs.beta_1*np.eye(76))
    x = reconstruct_x(vec[76:].reshape(9,127,76), w)
    x = x.reshape(-1,76**2)
    z = np.linalg.lstsq(x.T, inputs.W.ravel() @ reconstruct_x(
        vec[76:].reshape(9,127,76),inputs.w).reshape(-1,76**2),rcond=None)[0]
    loss = objective(vec[:76],base,x)
    initial = np.sqrt(2*loss(z)[0])
    fit = minimize(loss,z,method="L-BFGS-B",jac=True,
                   options=dict(maxiter=500,ftol=1e-15,gtol=1e-10,maxcor=30,maxls=80))
    candidate = replace(inputs,w=w,W=fit.x.reshape(9,-1))
    metrics = verify.evaluate_words(candidate,p["angle_words"],p["tree_edges"],7)
    assert abs(metrics["error_1"]-np.sqrt(2*fit.fun)) < 1e-9
    assert abs(metrics["error_2"]-weights["error_2"]) < 1e-9
    print(json.dumps(dict(initial_error_1=initial,iterations=fit.nit,
                          reason=fit.message,metrics=metrics),indent=2))


if __name__ == "__main__":
    run(*sys.argv[1:])
