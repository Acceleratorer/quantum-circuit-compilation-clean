"""Split the chemistry normalization into the parts that set lambda_eff.

lambda_eff = sqrt(E_gap * D) with D = 2 * Lambda - E_gap. Adding weight to W
raises E_gap and 2 * Lambda by the same 0.5 * sum(W^2), so D is the quantity a
new factorization must lower once E_gap sits on its floor.

Usage: python decompose.py <verifier_dir> <submission.npz> [out.json]
"""
import json
import sys
from pathlib import Path

import numpy as np

verifier_dir, npz = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(verifier_dir.parent))
from dfthcsos import verify  # noqa: E402
from dfthcsos.scoreinfra import dfthc_math as dm  # noqa: E402

inp = verify.load_inputs(npz)
z = np.load(npz)
brot = int(np.max(z["angle_words"])).bit_length()
metrics = verify.evaluate_words(inp, z["angle_words"], z["tree_edges"], brot)

w, W, S, beta_1, ref = inp.w, inp.W, inp.S, inp.beta_1, inp.ref
words = np.asarray(z["angle_words"])
u_all = dm.reconstruct_u_vectors(words / (1 << (brot - 1)), z["tree_edges"])
_, u_b = dm.split_u_vectors(u_all, w)
X = dm.reconstruct_x(u_b, w)
X = np.tril(X) + np.swapaxes(np.tril(X, k=-1), -1, -2)
h1_thc = ref["oei"] - 0.5 * np.einsum("prrq->pq", ref["tei"])
eig = np.linalg.eigvalsh(dm.build_h1_prime(h1_thc, S, beta_1, ref["electrons"], W, X))

w_B = W + w.sum(axis=1)
l1 = np.abs(w).sum(axis=1)
lam_h1 = float(np.abs(eig).sum())
lam_h2 = float(0.25 * np.sum((l1 + np.abs(w_B)) ** 2))
Lambda = lam_h1 + lam_h2
E_gap = metrics["E_gap"]
D = 2 * Lambda - E_gap
# D = 2*sum(eig>0) + [2*lam_h2 - 0.5*sum W^2] + (ecore - E_upper - eta*beta_1)
d_one = float(2 * eig[eig > 0].sum())
d_two = float(2 * lam_h2 - 0.5 * np.sum(W**2))
d_const = float(ref["ecore"] - inp.energy_upper - ref["electrons"] * beta_1)
rank_r, bases_b, copies_c = w.shape
out = {
    "shape": {"R": rank_r, "B": bases_b, "C": copies_c, "brot": brot},
    "verifier": {k: metrics[k] for k in ("error_1", "error_2", "Lambda", "E_gap", "lambda_eff")},
    "Lambda_h1": lam_h1,
    "Lambda_h2": lam_h2,
    "D": D,
    "D_parts": {"one_body_positive": d_one, "two_body": d_two, "constant": d_const,
                "sum": d_one + d_two + d_const},
    "positive_eigenvalues": int((eig > 0).sum()),
    "electrons": int(ref["electrons"]),
    "beta_1": beta_1,
    "sum_W2": float(np.sum(W**2)),
    "heuristic": verify.heuristic_costs(76, rank_r, bases_b, copies_c, brot),
}
text = json.dumps(out, indent=2)
print(text)
if len(sys.argv) > 3:
    Path(sys.argv[3]).write_text(text + "\n", encoding="utf-8")
