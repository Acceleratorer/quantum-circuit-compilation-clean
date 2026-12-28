---
id: exp-c010
title: Public chemistry loaders 4dd560f0 on the exp-c009 bundle
task: chemistry
status: done
date: 2026-12-28
---

## Question

The daily scan of 2026-12-28 found one public file set cheaper than ours by a useful margin: chemistry `4dd560f0`. Does it pass the official verifier, and does it raise the team best?

## Source

youichwada/vqcc-33-98422-v33-quotient-3-group-dfthc (youich wada, released 2026-12-27 21:21 UTC). `4dd560f0` is the hash of the 16-file set. Its table `submission.npz` is `31f132eb`, the same as ours; 14 of the 15 loaders differ (`angle_k_8` is unchanged).

## Verification

Private Kaggle CPU kernel `accelra/qcc-frontier-chemistry-4dd560f0e071`, unmodified official verifier:

| | ours (exp-c009) | `4dd560f0` |
|---|---:|---:|
| status | PASS | PASS |
| cost | 243,616,337.10 | 243,578,378.80 |
| Toffoli | 12,836 | 12,834 |
| qubits | 405 | 405 |
| λ_eff | 46.86209 | 46.86209 |

## Submission

Base bundle 60571362 (inverse `9471ca02`, DQI `84a27bda`) with these 16 files. Zip SHA-256 `7bd1403f…`, projected 33.98417 on a clean DQI draw.

| submission | public |
|---|---|
| 60586271 | **33.98416**, new team best (was 33.98240, 60571362) |

The bundle is now the base in `scripts/frontier_baseline.json`. The final pair on the Submissions page was not changed; only the user can select it. 60586271 has the same DQI file as 60571362 and cheaper chemistry, so it is the natural replacement for that pick.
