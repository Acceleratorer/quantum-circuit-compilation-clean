---
id: exp-f215
title: Rebuild frozen DQI with official Kaggle verifier
task: dqi
status: done
date: 2026-12-23
commit: pending
result: Frozen kit rebuilt byte-identically and officially verified, but cost is worse than M15.
---

## Hypothesis
The checked-in frozen DQI entry can be rebuilt byte-for-byte from the current official Kaggle verifier inputs on this host. Reproducing the incumbent is a prerequisite for testing any structural option safely.

## Prediction
The build will either reproduce the known DQI hash `3c03fa53...` or fail due to the platform-specific Linux sandbox/runtime dependency. If it reproduces, an official 102,400-shot verifier run will pass with the incumbent cost near 304.626B.

## Method
The build was run on Kaggle with the current official competition package. Kaggle's Linux runtime was used because the checked-in rebuild script invokes `/usr/bin/env` and requires the official `kickmix` shared library. The verifier was run with `PYTHONPATH` pointed at the mounted `kickmix` directory. No Kaggle submission was made.

## Results

| metric | prediction/baseline | result |
|---|---:|---:|
| circuit SHA-256 | `3c03fa53...` | `3c03fa53dd86be8e2ea3caa5d37597d371bc49426605a57a6ae8d31adc3c2ef3` |
| qubits | 889 | 889 |
| verified shots | 102,400 | 102,400 |
| value errors | 0 expected | 3 |
| phase errors | 0 | 0 |
| DQI cost | about 304.626B expected | 317.508715032B |
| max Toffoli count | — | 333,684 |
| mean Toffoli count | — | 333,238.01297851565 |
| reaction depth | — | 39,067 |

## Conclusion
The prediction partially held. The frozen entry rebuilt byte-identically and passed the official verifier gate, but its measured cost is worse than exp-f212's M15 receipt. It is a reproducibility baseline, not a replacement candidate. Future source work must beat 304.626614B before promotion.

## Deviations
The first Kaggle run failed because the kit directory was not staged into the script runtime. The second run built successfully but the verifier lacked the `kickmix` path. The final run corrected both packaging and `PYTHONPATH`; the circuit itself was unchanged.

## Status
- 2026-12-23 03:00 UTC: Kaggle build and verifier complete. Circuit hash and official PASS recorded. Next step is a new preregistered source variant that targets a measured reduction below 304.626614B.
