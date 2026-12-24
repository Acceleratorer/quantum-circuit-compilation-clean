---
id: exp-c003
title: Official verifier check of the public 33.94667 portfolio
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

## Checks

Kernel `accelra/qcc-exp-c003-verify-portfolio` (private, CPU) runs chemistry, inverse square root, and DQI at the default salt and at the salt `exp-c003`.
