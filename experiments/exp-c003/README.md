---
id: exp-c003
title: Official verifier checks of public portfolios above 33.94354
task: all
status: done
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

## A cheaper public decoder

Vladislav Lavrentev's [266 fewer Toffolis on 900 qubits](https://www.kaggle.com/code/lightningv08/33-94229-15-loaders-6-fewer-toffolis) decoder `e00da566` averages 315,398 Toffolis per shot against 315,580 for `f49a1192`. Version 2 of the kernel ran it on four salts ([`verify_33.95311.json`](verify_33.95311.json)); all pass:

| Salt | DQI cost | Failed shots |
|---|---:|---:|
| default | 304,334,620,738 | 0 |
| `exp-c003` | 305,729,257,278 | 1 |
| `exp-c003-b` | 305,733,019,218 | 1 |
| `exp-c003-c` | 304,332,926,274 | 0 |

One failed shot costs 0.46% of DQI, about 0.05 points, which is eight times what the shorter decoder gains. Two failed draws in four, plus one in the author's two, against none in our two draws of `f49a1192`. These samples are too small to rank the two decoders by failure rate.

The bundle with `e00da566` and the unchanged inverse and chemistry was submitted as 60398584 on 2026-12-24 (projected 33.95311 with no failed shot, about 33.901 with one). Result: **33.85737**, below 33.94667. That matches about two failed shots on the board draw (33.95311 with none, about 33.90 with one), so the board drew this decoder badly. The team best stays 33.94667 (60396723, `f49a1192`).

The private evaluation draws new shots, so the final selection should rest on failure rates, not on one board draw. Private CPU kernels `accelra/qcc-exp-c003-salts-f49a1192` and `accelra/qcc-exp-c003-salts-e00da566` run 12 more salts each (`exp-c003-s00` to `s11`).

## Salt checks

Twelve more salts (`exp-c003-s00` to `s11`), 102,400 shots each:

| Decoder | Failed shots per run | Mean |
|---|---|---:|
| `e00da566` | 1, 1, 2, 1, 1, 1, 1, 3, 0, 0, 1, 2 | 1.17 |
| `f49a1192` | 2, 0, 0, 3, 2, 0, 0, 1, 0, 1, 2, 2 | 1.08 |

With the earlier salts, `f49a1192` has 13 failed shots in 14 runs (0.93 per run) and `e00da566` 16 in 16 (1.00). The two rates are equal within sampling noise (about 4 counts either way), so the expected costs differ by under 0.05%, less than the noise. The board scores (33.94667 against 33.85737) come from one draw each and do not rank the decoders. Either is a fair final choice; selecting both submissions as the final pair covers the draw.
