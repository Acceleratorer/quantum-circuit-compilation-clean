---
id: exp-c003
title: Official verifier checks of public portfolios above 33.94354
task: all
status: running
date: 2026-12-24
---

## Question

Does the public bundle behind 33.94667 pass the unmodified official verifiers, so that it can replace our 33.94354 submission?

## Inputs

`submission.zip` from goodpjw2008's public notebook [QCC | Past the One-Norm Kink](https://www.kaggle.com/code/goodpjw2008/qcc-past-the-one-norm-kink-lb-33-9466), pinned by member SHA-256 in [`verify_portfolio.py`](verify_portfolio.py):

- `invsqrt.kmb` `064a11bf` by lijiancheng123 and `dfthcsos/` (table `c51abff3`) are byte-identical to our submission 60388247.
- `dqi.kmb` `f49a1192` by Atakan Aldemir is new: 84 fewer Toffolis per shot than `8cc4841a` ([source](https://www.kaggle.com/code/atakanaldemir/qcc-phase-checks-and-shorter-xor-networks)).

## Result

All four runs of the unmodified verifiers pass ([`verify_33.94667.json`](verify_33.94667.json), private Kaggle CPU kernel `accelra/qcc-exp-c003-verify-portfolio`, version 1):

| Task | Cost | Notes |
|---|---:|---|
| Chemistry | 243,995,920.05 | 12,856 Toffolis, 405 qubits |
| DQI, default salt | 304,509,667,137 | 0 failed shots |
| DQI, salt `exp-c003` | 304,508,145,831 | 0 failed shots |
| Inverse square root | 58,597.44 | 200,540,928 shots |

Codex had already submitted this bundle on 2026-12-24 13:46 UTC (submission 60396723, exp-331): **33.94667**. It was not submitted again from here.

## Next: a cheaper public decoder (running)

Vladislav Lavrentev's [266 fewer Toffolis on 900 qubits](https://www.kaggle.com/code/lightningv08/33-94229-15-loaders-6-fewer-toffolis) decoder `e00da566` averages 315,398 Toffolis per shot against 315,580 for `f49a1192`, a projected 33.95311 with no failed shot. Its author saw one value error on a second draw (33.90133), so version 2 of the kernel checks four salts before anything is submitted.
