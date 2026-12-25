---
id: exp-c005
title: Does the newer Aldemir DQI decoder a2171054 fail less often?
task: dqi
status: ready_for_submit_quota_exhausted
date: 2026-12-25
---

## Question

Atakan Aldemir's notebook now ships `dqi.kmb` `a2171054`, which uses 186 fewer Toffolis per shot than our `f49a1192` (an earlier version of the same notebook). Does it pass the official verifier, how often does it fail a shot, and which two submissions should be the final pair?

## Inputs

- `a2171054` (`a217105416bf…d09e`): `submission.zip:dqi.kmb` of [atakanaldemir/qcc-phase-checks-and-shorter-xor-networks](https://www.kaggle.com/code/atakanaldemir/qcc-phase-checks-and-shorter-xor-networks). The same file is also in gatewood/how-to-hit-33-95330-quantum-exact-lab.
- Runs of `f49a1192` and `e00da566` from [exp-c003](../exp-c003/README.md), plus three more salts of `e00da566` (`frontier-a` to `-c`) from the frontier kernel test of 2026-12-25.

## Method

Private CPU kernel `accelra/qcc-frontier-dqi-a2171054` (version 1, [`scripts/frontier_kernel.py`](../../scripts/frontier_kernel.py)) runs the unmodified `verify_submission_dqi.py` one salt at a time. It uses the 16 salts exp-c003 gave the other two decoders: the default, `exp-c003`, `exp-c003-b`, `exp-c003-c` and `exp-c003-s00` to `s11`. Each run has 102,400 shots. [`runs.json`](runs.json) holds every run of the three decoders, and [`compare.py`](compare.py) prints the tables below.

## Result

All 16 runs pass, with 900 qubits and 7 failed shots in total:

| Decoder | Runs | Failed shots | Per run | Clean runs | Mean cost | Clean cost | Mean T | GM clean | GM mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `f49a1192` | 14 | 13 | 0.93 | 7 | 3.05710e11 | 3.04509e11 | 315,579 | 33.94669 | 33.90218 |
| `e00da566` | 19 | 18 | 0.95 | 6 | 3.05597e11 | 3.04334e11 | 315,398 | 33.95320 | 33.90636 |
| `a2171054` | 16 | 7 | 0.44 | 10 | 3.04928e11 | 3.04330e11 | 315,393 | 33.95336 | 33.93114 |

The GM columns are board scores with our invsqrt (`064a11bf`) and chemistry (`c51abff3`), scaled from 33.94667: "clean" is a draw with no failed shot, and "mean" is the expected score over the runs. The standard error of a mean cost is 2 to 4 × 10⁸, about 0.1%.

`a2171054` fails about half as often as the other two (rate ratio 0.47). Given the 38 failed shots of all three, the chance that it would get 7 or fewer by luck at the shared rate is 0.040 (one-sided binomial test). Its expected cost is 0.26% below `f49a1192`, worth about +0.03 points. Its clean cost is lower too, by 0.06%.

## Final pair

Kaggle scores the better of the two final picks on the private draw. The verifier seeds its shots from the SHA-256 of the circuit's canonical `.kmb` serialization plus a salt (`_circuit_sha256` in `verify_submission_dqi.py`). The board shows the same: 60398584 and Codex's 60401238 share `e00da566` but differ in the other files, and both scored 33.85737. So two picks with the same DQI circuit share one private draw, and each pick should have its own circuit. Modelling a private draw as one more run of the decoder, drawn from its own runs:

| Pair | P(at least one clean draw) | Expected best GM |
|---|---:|---:|
| `a2171054` + `e00da566` | 0.74 | 33.93947 |
| `a2171054` + `f49a1192` | 0.81 | 33.94136 |
| `a2171054` + an equivalent copy of `a2171054` with its own draw | 0.86 | 33.94591 |

The edge of `f49a1192` over `e00da566` comes from its 7 clean runs in 14, against 6 in 19. With equal Poisson rates, the two pairs tie (about 0.78). A second copy of `a2171054` with an equivalent but different circuit (for example, one extra X–X pair) would get its own draw and gives the best pair. It needs a new file and a verifier pass.

## Conclusion

- `a2171054` passes the official verifier on 16 salts. It is cheaper when clean and fails about half as often as `f49a1192`, so it replaces `f49a1192` in our bundle.
- `scripts/frontier.py build` now compares expected (mean) costs when a DQI candidate has eight or more salts. It built `tmp/daily-scan/submission-a2171054.zip` (SHA-256 `88df3dab…f842`, 18 members, only `dqi.kmb` changed; projected 33.95341 on a clean draw, about 33.90 with one failed shot). The day's five submissions were used up, so it goes in after the 2026-12-26 00:00 UTC reset.
- Final pair: the `a2171054` bundle, plus 60396723 (`f49a1192`, 33.94667) unless a verified second copy of `a2171054` is made.
