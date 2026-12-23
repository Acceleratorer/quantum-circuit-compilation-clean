---
id: exp-f175
title: Verify and package the public portfolio
task: all
status: done
result: Default V6 passed 200540928 shots. All 18 files pinned. Projected GM 33.68479268.
date: 2026-12-22
---

> **Benchmark only.** [Exp-f193](../../experiments/exp-f193/README.md) found that 14 public chemistry loaders pass sequential verification but disagree with the documented XOR on other target words. Keep these archives out of submission pending correction or clarification.

## Hypothesis

The exp-f174 V6 circuit retains its advantage under the default verification schedule when paired with exp-f171 DQI and exp-f169 chemistry.

## Prediction

Expect inverse Q36, mean 1425–1427 Toffolis, cost 59850–59865, chemistry Q405 and 12862 Toffolis, and composite 33.683–33.686. Any verifier failure or hash mismatch rejects the package.

## Method

Run the official inverse and chemistry verifiers with default options on tmp/v6.kmb and tmp/portfolio_verify/dfthcsos. Reuse the full exp-f171 DQI receipt only for identical bytes. Check 18 members with src/tools/package.py and recompute the local geometric mean. Keep competition assets local.

## Results

| Task | Verified shots | Qubits | Local cost |
|---|---:|---:|---:|
| [Inverse](invsqrt.json) | 200,540,928 | 36 | 59,855.503683 |
| [DQI](../../evals/2026-12-22-exp171-dqi.json) | 102,400 | 900 | 304,972,132,671.946 |
| [Chemistry](dfthcsos.json) | 78,016 | 405 | 244,109,794.947 |

The prediction held. The inverse averaged 1425.68706042 Toffolis with 33 rotations and worst tolerance usage 99.88234% at x=484. Chemistry used 12,862 Toffolis. The DQI receipt reports zero phase and value errors. The [archive manifest](manifest.json) passed all checks. The [combined receipt](results.json) binds the three reports to the 151,368,879-byte ZIP.

## Conclusion

Local GM **33.68479268** supersedes the one-shot estimate in exp-f174. The [account score](../../evals/2026-12-22-leaderboard.json) belongs to a separate submission. No leaderboard score or prize eligibility is claimed for this ZIP.

## Status

2026-12-22 complete. [Rebuild instructions and upstream sources](../../module/public-portfolio.md). No submission made.
