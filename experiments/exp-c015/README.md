---
id: exp-c015
title: Cheaper public inverse 2815380b and chemistry loaders at 3,188 CCX (34.02947)
task: portfolio
status: done
date: 2026-12-30
---

## Question

Do the cheaper public inverse square root `2815380b` and chemistry loader set `0e287068` pass the unmodified official verifiers and raise the team score together?

## Inputs

- `invsqrt.kmb` from Atakan Aldemir's public notebook [atakanaldemir/qcc-carry-paths-and-phase-budgets](https://www.kaggle.com/code/atakanaldemir/qcc-carry-paths-and-phase-budgets), SHA-256 `2815380b54e80166ebe70a2674de46e172624c58b1da6eab5eea4da8339be846`, released 2026-12-29 18:05 UTC.
- `dfthcsos/` from the public notebook [avazaku/15-loaders-1-600-layers](https://www.kaggle.com/code/avazaku/15-loaders-1-600-layers) (author in the manifest: Sargis Khachatryan), manifest SHA-256 `0e2870685a65ebd6bfe2b04a44ae7e5ee388987b16df339bed99aa6afd0a8051`, released 2026-12-29 19:04 UTC. All 15 loaders are replaced; `submission.npz` is identical to ours.
- DQI stays our pinned `84a27bda`.

## Result

Private Kaggle CPU kernels, official verifiers:

| Task | Kernel | Verdict | Cost | x previous |
|---|---|---|---:|---:|
| InvSqrt | `accelra/qcc-frontier-invsqrt-2815380b54e8` | PASS, 200,540,928 shots, worst error 0.99874 of tolerance | 58,468.36 | 0.999063 |
| Chemistry | `accelra/qcc-frontier-chemistry-0e2870685a65` | PASS, 3,188 CCX per pass (was 3,193), 405 qubits | 242,895,129.49 | 0.999219 |

The scan allows one submission per run, so both circuits went into one bundle: `frontier.py build` ran for InvSqrt, then for chemistry on top of that zip through a scratch baseline, with every gate active.

Zip SHA-256 `5babc97f9b9077d6dbe91c43e559191cb1e883051018372d5d534ab5a66f2754`. Submission **60691812**: **34.02947** (projected 34.02946), above the baseline 34.00997 and Codex's 34.02263 (60671218).

`frontier.py promote` updates the cost of one task only; the InvSqrt cost and hash in the baseline were filled in from its build record.

## Follow-up

- `frontier.py scan` can miss notebook claims on Windows: the Kaggle CLI fails on non-cp1252 author names and the scan reports no claims without an error. Setting `PYTHONIOENCODING=utf-8` avoids it; the script is not changed yet.
- The final pair selected earlier does not include this submission; changing it is a manual step.
