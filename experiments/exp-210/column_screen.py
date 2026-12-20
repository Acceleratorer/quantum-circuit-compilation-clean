"""Screen the chemistry column count using the official fixed shifts and angle table."""

import io
import json
import sys
import zipfile

import numpy as np


def prepare(archive, verifier_dir):
    sys.path.insert(0, verifier_dir)
    import verify
    from scoreinfra.dfthc_math import reconstruct_u_vectors

    with zipfile.ZipFile(archive) as source:
        data = np.load(io.BytesIO(source.read("dfthcsos/submission.npz")))
        params = dict(data)
    words, tree = params["angle_words"], params["tree_edges"]
    inputs = verify.load_inputs(params)
    # Lower-triangle coordinates weighted to preserve the Frobenius norm.
    i, j = np.tril_indices(76)
    scale = np.where(i == j, 1.0, np.sqrt(2.0))
    target = inputs.ref["tei"][i[:, None], j[:, None], i, j] * scale[:, None] * scale
    shift = np.outer(inputs.S[i, j] * scale, i == j)
    target += (shift + shift.T) * 0.5
    spectrum = np.linalg.eigvalsh(target)[::-1]
    tail = np.cumsum(spectrum[::-1] ** 2)
    vectors = reconstruct_u_vectors(words / 64, tree)[76:]
    leaves = vectors[:, i] * vectors[:, j] * scale
    basis = np.linalg.qr(leaves.T, mode="reduced")[0]
    reduced = basis.T @ target @ basis
    outside = np.linalg.norm(target - basis @ reduced @ basis.T) ** 2
    blocks = np.array([np.linalg.qr(basis.T @ p.T)[0].T for p in leaves.reshape(9, 127, -1)])
    flat = blocks.reshape(1143, -1)
    gram = (flat @ flat.T).reshape(9, 127, 9, 127).transpose(0, 2, 1, 3).copy()
    rhs = blocks @ reduced @ blocks.transpose(0, 2, 1)
    transform = blocks @ (basis.T @ leaves.T).T.reshape(9, 127, -1).transpose(0, 2, 1)
    initial = transform @ params["W"]

    def residual(b):
        diff = reduced - sum(blocks.transpose(0, 2, 1) @ b @ blocks)
        return float(np.sqrt(outside + np.linalg.norm(diff) ** 2))

    return (verify, params, inputs, spectrum, tail, outside, gram, rhs, transform, initial, residual)


def analyze(archive, verifier_dir):
    (verify, params, inputs, spectrum, tail, outside, gram, rhs, transform,
     initial, residual) = prepare(archive, verifier_dir)
    words, tree = params["angle_words"], params["tree_edges"]
    report = dict(min_rank_spectral=int(np.count_nonzero(tail > 0.02**2)),
                  fixed_span_floor=float(np.sqrt(outside)), sweeps=41, trials={})
    for columns in (45, 44, 43, 42, 40):
        b = initial @ initial.transpose(0, 2, 1)
        # Each block has an orthonormal basis. The nearest PSD matrix of
        # bounded rank is the positive part of its leading eigenspace.
        for _ in range(report["sweeps"]):
            for k in range(9):
                local = rhs[k] - sum(gram[k] @ b @ gram[k].transpose(0, 2, 1)) + b[k]
                d, u = np.linalg.eigh(local)
                x = u[:, -columns:] * np.sqrt(np.maximum(d[-columns:], 0))
                b[k] = x @ x.T
        costs = verify.heuristic_costs(76, 9, 127, columns, 7)
        trial = dict(error_2=residual(b), spectral_floor=float(np.linalg.norm(spectrum[9*columns:])),
                     fixed_loader_qt=(6440 + costs["toffoli"]) * (35 + costs["qubits"]))
        if columns == 45:
            d, u = np.linalg.eigh(b)
            weights = np.linalg.solve(transform, u[:, :, -45:] * np.sqrt(d[:, None, -45:]))
            left, _, right = np.linalg.svd(weights.transpose(0, 2, 1) @ params["W"])
            weights = weights @ left @ right
            # Keep H2_I fixed and align the columns to the parent before evaluating.
            from dataclasses import replace
            updated = dict(params, W=weights)
            w, offset, _, _ = verify.native_inputs(updated)
            candidate = replace(inputs, w=w, W=offset)
            metrics = verify.evaluate_words(candidate, words, tree, 7)
            assert abs(metrics["error_2"] - trial["error_2"]) < 1e-9
            trial["word_metrics"] = metrics
        report["trials"][columns] = trial
    return report


if __name__ == "__main__":
    print(json.dumps(analyze(*sys.argv[1:]), indent=2))
