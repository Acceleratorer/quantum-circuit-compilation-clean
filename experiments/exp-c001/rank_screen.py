"""How low can the copy count C go with the submitted dictionaries held fixed?

For each rho the two-body model is sum_c X^(rho c) (x) X^(rho c) with
X^(rho c) = sum_b w_b^(rho c) P_b^(rho), P_b = u_b u_b^T. Writing Phi for the
N^2 x (R*B) matrix of vec(P_b) and M^rho = A^rho A^rho^T (A^rho = w[rho], B x C),

    error_2^2 = tr(M K M K) - 2 tr(M F) + ||G||^2,  K = Phi^T Phi,  F = Phi^T G Phi,

with M block diagonal over rho and G the shifted target of the verifier.
Refitting A by L-BFGS at a smaller C gives the best error_2 these words allow.

Usage: python rank_screen.py <verifier_dir> <submission.npz> <out.json> [C ...]
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

verifier_dir, npz, out_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
copies = [int(c) for c in sys.argv[4:]] or [45, 44, 42, 40, 36, 32]
sys.path.insert(0, str(verifier_dir.parent))
from dfthcsos import verify  # noqa: E402
from dfthcsos.scoreinfra import dfthc_math as dm  # noqa: E402

t0 = time.time()
inp = verify.load_inputs(npz)
z = np.load(npz)
words = np.asarray(z["angle_words"])
brot = int(words.max()).bit_length()
w0, S, ref = inp.w, inp.S, inp.ref
R, B, C0 = w0.shape
N = ref["oei"].shape[0]
u_all = dm.reconstruct_u_vectors(words / (1 << (brot - 1)), z["tree_edges"])
u_all = u_all / np.linalg.norm(u_all, axis=1, keepdims=True)
u = u_all[N:].reshape(R, B, N)

# Phi columns: vec(u u^T), symmetrized from the lower triangle exactly as the verifier does.
P = np.einsum("rbp,rbq->rbpq", u, u)
P = np.tril(P) + np.swapaxes(np.tril(P, k=-1), -1, -2)
Phi = P.reshape(R * B, N * N).T  # (N^2, R*B)

G = np.array(ref["tei"], dtype=np.float64).reshape(N, N, N, N)
d = np.arange(N)
G[:, :, d, d] += 0.5 * S[:, :, None]
G[d, d, :, :] += 0.5 * S[None, :, :]
G = G.reshape(N * N, N * N)
g2 = float(np.sum(G * G))
GPhi = G @ Phi
del G
F = Phi.T @ GPhi
K = Phi.T @ Phi
del GPhi
print(f"setup {time.time() - t0:.1f}s", flush=True)

idx = [slice(r * B, (r + 1) * B) for r in range(R)]


def err2(A_flat, C):
    A = A_flat.reshape(R, B, C)
    M = np.zeros((R * B, R * B))
    for r in range(R):
        M[idx[r], idx[r]] = A[r] @ A[r].T
    MK = M @ K
    val = np.sum(MK * MK.T) - 2 * np.sum(M * F) + g2
    # d/dM = 2 K M K - 2 F ; d/dA_r = 2 (dM)_rr A_r
    gM = 2 * (K @ MK) - 2 * F
    gA = np.stack([2 * gM[idx[r], idx[r]] @ A[r] for r in range(R)])
    return val, gA.ravel()


def fit(A0):
    C = A0.shape[2]
    res = minimize(err2, A0.ravel(), args=(C,), jac=True, method="L-BFGS-B",
                   options={"maxiter": 3000, "maxcor": 30, "ftol": 1e-16, "gtol": 1e-12})
    return res.x.reshape(R, B, C), float(np.sqrt(max(res.fun, 0.0))), int(res.nit)


base = float(np.sqrt(max(err2(w0.ravel(), C0)[0], 0.0)))
print(f"submitted w: error_2 {base:.9f}", flush=True)
rows = []
for C in copies:
    # Warm start: keep the C strongest columns of the submitted weights per rho.
    norms = np.linalg.norm(w0, axis=1)  # (R, C0)
    A0 = np.zeros((R, B, C))
    for r in range(R):
        keep = np.argsort(-norms[r])[:C]
        A0[r, :, :min(C, C0)] = w0[r][:, keep[:min(C, C0)]]
    t = time.time()
    A, e2, nit = fit(A0)
    signs = np.sign(A).sum(axis=1)
    mixed = int(np.sum(np.abs(signs) < B - np.sum(A == 0, axis=1)))
    rows.append({"C": C, "error_2": e2, "iterations": nit, "seconds": round(time.time() - t, 1),
                 "columns_with_mixed_signs": mixed})
    print(rows[-1], flush=True)

out = {"source": str(npz), "shape": [R, B, C0], "brot": brot, "submitted_error_2": base,
       "gate": 0.02, "fits": rows}
out_path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
