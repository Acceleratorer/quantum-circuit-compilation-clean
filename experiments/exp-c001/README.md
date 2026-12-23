---
id: exp-c001
title: Chemistry lambda_eff floor and copy-count rank screen
task: dfthcsos
status: running
date: 2026-12-23
---

## Question

Can a new factorization with a lower one-norm `Lambda` cut the chemistry cost `lambda_eff * T * Q`? If not, which part of the shape is worth refitting?

## Result 1: lambda_eff is at its floor

[`decompose.py`](decompose.py) reproduces the verifier on the retained factorization (exp-302 inputs, SHA-256 `8e7ed8f4…5e08fd1`) and writes [`decompose_exp302.json`](decompose_exp302.json).

`lambda_eff = sqrt(E_gap * D)` with `D = 2 * Lambda - E_gap`. From `dfthc_math.evaluate_dfthc_vectors`:

```text
D = 2 * sum(positive eigenvalues of h1_prime)
  + 0.5 * sum_(rho c) [ (|w|_1 + |w_B|)^2 - W^2 ]
  + (ecore - E_upper - eta * beta_1)
```

- The first two terms are never negative. The second holds because `|W| <= |w_B| + |w|_1`.
- The verifier replaces the submitted `H1_I` and `Hsym_lower` with fixed shifts, so `beta_1` is the same for every submission. The constant is **559.132**.
- `E_gap` must exceed **3.914898** Ha.

So every valid submission has `lambda_eff >= sqrt(3.914898 * 559.132) = 46.786`. The retained factorization has **46.8625**, with D = 560.958 (one-body 1.825, two-body 0.0008). At most **0.16%** of chemistry cost remains in `lambda_eff`. A large `Lambda`, here 282.4, costs nothing on its own: adding weight to `W` raises `E_gap` and `2 * Lambda` by the same amount and leaves D unchanged.

The chemistry lever is therefore `T * Q` alone. It depends on the shape (R, B, C, brot) and on the loaders.

| Shape change | Heuristic Toffolis per shot | Change |
|---|---:|---:|
| R 9, B 127, C 45, brot 7 (retained) | 6,422 | — |
| C 44 | 6,341 | −81 |
| C 40 | 6,024 | −398 |
| B 100 | 5,963 | −459, plus 243 fewer loader words |
| brot 6 | 6,122 | −300, plus narrower words |

## Result 2: copy-count rank screen (running)

[`rank_screen.py`](rank_screen.py) holds the decoded leaves fixed and refits `w` by L-BFGS at smaller C. It uses the closed form `error_2^2 = tr(MKMK) - 2 tr(MF) + ||G||^2` with `K = Phi^T Phi` and `F = Phi^T G Phi`. The submitted `w` reproduces the verifier's `error_2 = 0.019998682` exactly.

Main-line [exp-210](../exp-210/README.md) tried C = 44 by block sweeps and reached 20.568 mHa, above the 20 mHa gate. The unrestricted bound there is 12.381 mHa. This screen tests whether a joint fit gets under the gate.

It runs as the private Kaggle kernel `accelra/qcc-exp-c001-rank-screen` on the private dataset `accelra/qcc-exp-c001-inputs`, so it uses Kaggle's NumPy and does not load the local machine.

## Reproduce

```powershell
python -I experiments/exp-c001/decompose.py <data>/verifiers/dfthcsos <submission.npz> decompose.json
python -I experiments/exp-c001/rank_screen.py <data>/verifiers/dfthcsos <submission.npz> rank_screen.json 45 44 43 42 40
```
