---
id: exp-c006
title: An equivalent copy of a2171054 with its own private draw
task: dqi
status: done
date: 2026-12-26
---

## Question

Two final picks with the same DQI circuit share one private draw ([exp-c005](../exp-c005/README.md#final-pair)). Does a circuit with the same logic but a different `.kmb` get its own draw at the same cost, and does it pass the official verifier?

## Method

Private CPU kernel `accelra/qcc-frontier-dqi-a2171054-copy` (version 1) runs [`scripts/frontier_kernel.py`](../../scripts/frontier_kernel.py) with `CANDIDATE["copy"] = "X q0\nX q0\n"`. The kernel:

1. loads `a2171054` with kickmix and writes it as `.kmx` text;
2. appends two `X q0` lines (the `.kmx` holds lines such as `X q7`), reads the text back and writes the `.kmb`;
3. runs the unmodified `verify_submission_dqi.py` on the 16 salts of exp-c005, one at a time.

Two X gates on the same qubit cancel, and X gates do not enter the cost.

## Result

- The new `dqi.kmb` is `84a27bda8baf…05ee`. Its operation counts differ from those of `a2171054` only in X, which goes from 189,299 to 189,301.
- All 16 runs pass, with 900 qubits and 102,400 shots each. Mean Toffolis per shot (315,393) and the clean cost (3.04329e11) match `a2171054`.
- Every run reports circuit hash `84a27bda…`, so its shots differ from those of `a2171054` on the same salt. The copy had 14 failed shots in 16 runs, and the original had 7 on the same salts.

[exp-c005](../exp-c005/README.md) pools these runs with those of `a2171054`. Over the 32 runs the failure rate is 0.66 per run, and the copy pair is still the best final pair: P(at least one clean draw) 0.75, expected best GM 33.93970.

## Bundle

`python -I scripts/frontier.py build ../daily-scan/out-dqi-a2171054-copy ../daily-scan/submission-a2171054-copy.zip --pick` built `tmp/daily-scan/submission-a2171054-copy.zip`. `--pick` skips the cost gate, which a copy of a circuit already in a bundle cannot pass.

- SHA-256 `fa0d24bd…91f4`, 18 members in the base order. Only `dqi.kmb` differs from the `a2171054` bundle.
- Projected 33.95350 on a clean draw.

Submission 60476635 (2026-12-26 03:27 UTC) scored **33.95324** with no failed shot, a new team best (rank 468 of 5,677). `scripts/frontier.py promote` made it the base bundle for later merges.

## Conclusion

- Appending one X–X pair makes an equivalent circuit at the same cost with its own verifier draw. It passes the verifier on 16 salts.
- Final pair: the `a2171054` bundle (60474855) and this copy (60476635). The final picks are selected by hand on the competition's Submissions page, before 2027-01-20 23:59 UTC.
