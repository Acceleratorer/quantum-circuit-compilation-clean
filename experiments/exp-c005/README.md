---
id: exp-c005
title: Does the newer Aldemir DQI decoder a2171054 fail less often?
task: dqi
status: done
date: 2026-12-25
---

## Question

Atakan Aldemir's notebook now ships `dqi.kmb` `a2171054`, which uses 186 fewer Toffolis per shot than our `f49a1192` (an earlier version of the same notebook). Does it pass the official verifier, how often does it fail a shot, and which two submissions should be the final pair?

## Inputs

- `a2171054` (`a217105416bf…d09e`): `submission.zip:dqi.kmb` of [atakanaldemir/qcc-phase-checks-and-shorter-xor-networks](https://www.kaggle.com/code/atakanaldemir/qcc-phase-checks-and-shorter-xor-networks). The same file is also in gatewood/how-to-hit-33-95330-quantum-exact-lab.
- Runs of `f49a1192` and `e00da566` from [exp-c003](../exp-c003/README.md), plus three more salts of `e00da566` (`frontier-a` to `-c`) from the frontier kernel test of 2026-12-25.
- Runs of `84a27bda`, an equivalent copy of `a2171054` with its own draws, from [exp-c006](../exp-c006/README.md) (added 2026-12-26).

## Method

Private CPU kernel `accelra/qcc-frontier-dqi-a2171054` (version 1, [`scripts/frontier_kernel.py`](../../scripts/frontier_kernel.py)) runs the unmodified `verify_submission_dqi.py` one salt at a time. It uses the 16 salts exp-c003 gave the other two decoders: the default, `exp-c003`, `exp-c003-b`, `exp-c003-c` and `exp-c003-s00` to `s11`. Each run has 102,400 shots. exp-c006 ran the copy on the same 16 salts. [`runs.json`](runs.json) holds every run, and [`compare.py`](compare.py) prints the tables below. It pools the copy's runs with those of `a2171054`, because the two circuits run the same logic.

## Result

All 16 runs of `a2171054` pass, with 900 qubits and 7 failed shots in total. The copy's 16 runs also pass, with 14 failed shots:

| Decoder | Runs | Failed shots | Per run | Clean runs | Mean cost | Clean cost | Mean T | GM clean | GM mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `f49a1192` | 14 | 13 | 0.93 | 7 | 3.05710e11 | 3.04509e11 | 315,579 | 33.94669 | 33.90218 |
| `e00da566` | 19 | 18 | 0.95 | 6 | 3.05597e11 | 3.04334e11 | 315,398 | 33.95320 | 33.90636 |
| `a2171054` | 16 | 7 | 0.44 | 10 | 3.04928e11 | 3.04330e11 | 315,393 | 33.95336 | 33.93114 |
| `84a27bda` (copy of `a2171054`) | 16 | 14 | 0.88 | 6 | 3.05493e11 | 3.04329e11 | 315,393 | 33.95340 | 33.91022 |
| `a2171054` with its copy | 32 | 21 | 0.66 | 16 | 3.05210e11 | 3.04329e11 | 315,393 | 33.95337 | 33.92067 |

The GM columns are board scores with our invsqrt (`064a11bf`) and chemistry (`c51abff3`), scaled from 33.94667: "clean" is a draw with no failed shot, and "mean" is the expected score over the runs. The standard error of a mean cost is 2 to 4 × 10⁸, about 0.1%.

On its own 16 runs, `a2171054` failed about half as often as the other two (rate ratio 0.47, one-sided p = 0.040). With the copy's runs pooled in, it is 21 failed shots in 32 runs against 31 in 33: rate ratio 0.70, one-sided p = 0.13 (binomial test given all 52 failed shots). So the first 16 runs were partly luck, and the lower failure rate is no longer clear. `a2171054` is still the cheapest decoder both when clean (0.06% below `f49a1192`) and on average (0.16% below, about +0.02 points).

## Board scores

| Submission (2026-12-26) | DQI | Board score | Failed shots on the board draw |
|---|---|---:|---:|
| 60474855 | `a2171054` | 33.78209 | 4 |
| 60476635 | `84a27bda`, its copy | **33.95324** | 0 |

With our other two files, the verifier's repetition factor gives 33.95324, 33.90142, 33.85756, 33.81823 and 33.78204 for zero to four failed shots, so a board score shows its count. The author's own page has the same 33.78209 for this file: the board draw is fixed by the file. The private board uses another salt, so the low score says nothing about the private draw.

Counting the two board draws, this decoder has 25 failed shots in 34 runs (0.74 per run), and 17 of the 34 are clean. Public rewrites of the same decoder agree: the five layouts in [mingkangyan's notebook](https://www.kaggle.com/code/mingkangyan/vqcc-33-95330-fewer-gates-same-failed-shot) scored 33.95324 to 33.95330 four times and 33.85769 once (two failed shots), and all five fail on the same replayed input.

## Final pair

Kaggle scores the better of the two final picks on the private draw. The verifier seeds its shots from the SHA-256 of the circuit's canonical `.kmb` serialization plus a salt (`_circuit_sha256` in `verify_submission_dqi.py`). The board shows the same: 60398584 and Codex's 60401238 share `e00da566` but differ in the other files, and both scored 33.85737. So two picks with the same DQI circuit share one private draw, and each pick should have its own circuit. Modelling a private draw as one more run of the decoder, drawn from its own runs:

| Pair | P(at least one clean draw) | Expected best GM |
|---|---:|---:|
| `a2171054` + `e00da566` | 0.66 | 33.93439 |
| `a2171054` + `f49a1192` | 0.75 | 33.93652 |
| `a2171054` + its equivalent copy | 0.75 | 33.93970 |

At one shared Poisson rate (0.80 failed shots per run), any pair of independent draws has the same chance of a clean draw (0.70). The copy pair then wins on the cheaper clean cost of both its members, so it is the best pair under either model.

## Conclusion

- `a2171054` passes the official verifier on 16 salts, and its copy on 16 more. It is the cheapest decoder when clean and on average, so it replaces `f49a1192` in our bundle. Its failure rate (0.66 per run on 32 runs) is not clearly lower than that of `f49a1192` (0.93 on 14).
- `scripts/frontier.py build` now compares expected (mean) costs when a DQI candidate has eight or more salts. It built `tmp/daily-scan/submission-a2171054.zip` (SHA-256 `88df3dab…f842`, 18 members, only `dqi.kmb` changed; projected 33.95341 on a clean draw, about 33.90 with one failed shot). Submission 60474855 scored 33.78209, an unlucky board draw.
- Final pair: the `a2171054` bundle (60474855) and its copy (60476635, [exp-c006](../exp-c006/README.md)). If nobody selects them, Kaggle takes the two best public scores: the copy and an `f49a1192` bundle, 0.003 points worse in expectation.
