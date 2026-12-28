---
id: exp-c012
title: Cheapest public chemistry loader mix (3,193 CCX) and a priced-out plan to cut loaders further
task: portfolio
status: done
date: 2026-12-28
---

## Question

1. The public chemistry bundles share one angle table, so their loaders are interchangeable. How cheap is the best mix?
2. Can we lower the loaders ourselves by making more low angle bits follow a cheap code?

## 1. Loader mix

`angle_words` and `tree_edges` are identical in the C22, youichwada and Atakan bundles and in our base, so [`loaders.py`](loaders.py) takes the cheapest circuit for each of the 15 loaders.

| bundle | CCX per pass |
|---|---:|
| youichwada `4fa0eb7e` | 3,205 |
| Borrun C22 | 3,195 |
| **mix** | **3,193** |

The mix uses loaders 2, 3, 4, 6, 8 and 12 from C22 and everything else, with `submission.npz` `31f132eb`, from `4fa0eb7e`.

### Sources

- invsqrt `530d96b0`: atakanaldemir/qcc-one-square-two-xor-networks (Atakan Aldemir).
- Loaders 2, 3, 4, 6, 8, 12: borrun/c22-33-9915-how-eight-rows-saved-a-toffoli-gate (Borrun).
- Other loaders and the table: youichwada/vqcc-33-98608-v33-dual-3-group-dfthc.
- The table chain and the loader construction behind them were published by Syed Asad Ali.

### Verification (private Kaggle CPU kernels, unmodified official verifiers)

| file | kernel | result |
|---|---|---|
| invsqrt `530d96b0` | accelra/qcc-c012-invsqrt-530d96b0 | PASS on 200,540,928 shots. Cost 58,535.57 (ours: 58,537.84). Toffoli 1,386.94, Q 36, 33 rotations, worst error/tol 0.998744 |
| loader mix | accelra/qcc-c012-chemistry-mix-3193 | PASS. Cost 243,084,920.97 (ours: 243,578,378.80). lambda_eff 46.86209, T 12,808, Q 405 |

### Bundles

Built with [`combine.py`](combine.py). Projection on a clean DQI draw: **34.0076** (team best before: 33.98416).

| zip | DQI | SHA-256 | submission | public |
|---|---|---|---|---|
| c012-copy | 84a27bda | `c92f97bd…` | 60602339 | **34.00758**, new team best |
| c012-orig | a2171054 | `715ef40f…` | 60602349 | 33.83616: below projection, as before with this DQI file; its private draw is independent |

c012-copy is now the base bundle in `scripts/frontier_baseline.json`. Final pair: select **60602339 + 60602349** in place of 60571362 + 60571377.

## 2. More coded bits: not affordable

For loader k, a "relation" is an XOR of delta bits between batches k-1 and k that splits into a function of the high address plus a function of the low address ([`rel.py`](rel.py)). Loaders with 5 relations cost 238 CCX, with 11 cost 202 to 204, and with 12 cost 197 to 199.

The table sits exactly on both limits (`error_1` = `error_2` = 20 mHa), so any changed word must be paid for out of an `error_2^2` budget of 400 mHa^2. [`price.py`](price.py) gives the exact change for every single-cell step of 1 to 4 (checked against direct recomputation on three cells).

| change | saves | cost in `error_2^2` (mHa^2) |
|---|---|---:|
| Couple one slot's bit 0 across a group boundary ([`est.py`](est.py)) | one of five slots; all five give about 36 CCX | 99 to 7,800 |
| One more bit-1 parity relation, existing relations kept ([`chain.py`](chain.py)) | about 4 to 5 CCX, +0.008 points | 128 (loader 11), 131 (loader 6), 139 (loader 8), more elsewhere |

What could pay for it is far smaller. Improving steps of 4 recover at most 0.6 mHa^2, improving steps of any size up to 4 recover 10 if every code is ignored ([`free.py`](free.py)), and refitting the weights frees about 17 (19.58 mHa in [exp-c001](../exp-c001/README.md), without holding `error_1`).

Limits of this result: the costs are sums of single-cell prices at fixed weights, and the one-body rows are treated as free. The flips come from an alternating heuristic, so the minimum could be lower, but it would have to fall several times over to matter. A new table built from scratch around stronger codes is not excluded.

## Reproduce

The scripts use paths relative to a scratch folder beside the repo checkout that holds the public bundles. `chem.py` holds the shared code. Save its `target()` as `T.npy`, then run `price.py` (about 5 minutes) before `est.py`, `chain.py` and `free.py`.
