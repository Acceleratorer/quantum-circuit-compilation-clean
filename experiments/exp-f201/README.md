---
id: exp-f201
title: Stream low controls through the original high cache
task: dfthcsos
status: done
result: 3716 CCX per pass, 33.00279 local GM, Q405.
date: 2026-12-23
---

## Hypothesis

The four large loaders can preserve the original high scratch schedule by computing low controls only at use sites. Low function adjustments can also be deferred to separate passes when the cache is free.

## Prediction

Target under 300 CCX per affected loader and local GM above 33.0 with Q405 unchanged. Reject any implementation failing full XOR and phase checks.

## Method

Inspect Maoxin123 source schedules from exp-f175. Measure actual wire availability and low control combinations. Try moving the low cubic product out of the high cache or replacing expensive low terms with a separately synthesized residual. Reuse exp-f200 for other loaders. Require symbolic verification, alternate probes and default chemistry PASS before packaging.

## Results

| Loader | Exp-f200 CCX | Exp-f201 CCX |
|---|---:|---:|
| 1 | 320 | 299 |
| 5 | 320 | 293 |
| 7 | 320 | 304 |
| 11 | 320 | 299 |

[Chemistry](verifier.log) passed 78,016 shots at cost 262,937,109.25. The [projected GM](results.json) rose from 32.86889 to 33.00279. All 15 [symbolic checks](proofs.json) and 658,260 [alternate probes](checks.json) passed. No submission.

## Construction

[Stream](stream.py) enumerates 1,605 reachable four-dimensional spaces of Boolean functions on three address bits. One transition replaces a basis element by its XOR with a product of two preserved elements. The compiler groups uses by the high cache schedule and minimizes transitions for the selected order. A pair that cannot coexist uses two products plus a low-only correction.

[Build](build.py) keeps the Maoxin123 high-only schedule. The first output block temporarily exchanges three recomputable high products for three low functions. The last block compresses the future operand span before measurement. Both blocks can use all seven nonconstant low monomials. Measurement phases are corrected by solving in the span of singles and pairs of surviving high wires across all 153 high addresses. The independent checker covers each HMR coefficient on every valid address.

## Conclusion

The score prediction held. Loader 7 missed the gate target by five gates. The four loaders saved 85 CCX in total. Test broader scheduling windows or optimize the encoding order for the middle blocks next.

## Reproduction

Follow the [source restore guide](../../module/public-portfolio.md) with SciPy 1.18.1. Keep exp-f200 for the other 11 loaders. Reuse the exp-f188 inverse and M15 reports by hash. Source credits include Maoxin123 and Moran Zavdi. Run the default chemistry verifier before assembly.

## Status

2026-12-23 verified and packaged locally.
