---
id: exp-f207
title: Compress high address values using future truth-table demands
task: dfthcsos
status: done
result: 3494 CCX per pass at Q405, verified local projection 33.36308.
date: 2026-12-23
---

## Hypothesis

The four largest loaders may need fewer high address wires than the formal schedule suggests. Use truth tables over 153 valid high addresses to remove dependencies and retain only future controls. Spend recovered wires on low monomials to avoid streaming changes.

## Prediction

Expect at least two loaders below 280 CCX and total below 3600 at Q405. Reject any implementation failing symbolic XOR, phase or default verification.

## Method

At each high product, compare its prefix span to the remaining required controls and future product directions. Test if the new control demands can be met from a smaller live basis. Use phase correction with surviving pairs as in exp-f201. If fixed-order pressure remains high, test encoding low monomials in high wires or rearranging output blocks. Keep exp-f206 components when cheaper.

## Results and conclusion

[Measured high ranks](pressure.json) were 89 at all 63 snapshots per loader. Peak future demand modulo future products was 88. This leaves too little room to reserve three additional clean wires in the fixed schedule. The alternate encoding met both numerical predictions.

| Loader | Exp-f206 | Exp-f207 | Saved |
|---|---:|---:|---:|
| 1 | 296 | 260 | 36 |
| 5 | 292 | 259 | 33 |
| 7 | 295 | 260 | 35 |
| 11 | 295 | 259 | 36 |

The [planner](stream_high.py) encodes three low monomials by XORing each one into a subset of the high wires. For each block it propagates symbolic coefficients through the high-only CX and reset schedule. Every high CCX must have zero added coefficients on both controls and target. At an output use, both high combinations must supply the requested low coefficients. A greedy partition gives three blocks per loader.

The [compiler](build.py) switches encodings with at most three CCX per boundary. It computes the sign of each measured wire on the address truth table, then solves for a correction with Z and CZ on surviving wires. It restores the original high basis before the final exp-f201 batch. [Symbolic checks](proofs.json) cover all target words, addresses and measurement signs. [Alternate probes](checks.json) had no discrepancies.

[Default chemistry](verifier.log) passed 78,016 shots with cost 254,510,367.77. The [local projection](results.json) increased from 33.13405 to 33.36308. The inverse and M15 receipts are reused by digest. No submission.

## Reproduction

Follow the [source restoration guide](../../module/public-portfolio.md). Use pressure.py to remeasure the ranks. Run build.py, the isolated chemistry verifier and assemble.py from the repository root. Credits include the Maoxin123 high-product schedules, Moran Zavdi factorization and exp-f188 inverse authors.

## Results and conclusion

The fixed high schedule has rank 89 at all 63 snapshots. Future demand reaches 88 independent high functions, so no three high wires can be released under the tested order. The successful construction is a different factorization: encode three low monomials in live high wires and switch them only at output blocks. Four loaders improve by 33 to 36 CCX.

[Verifier](verifier.log) passed 78,016 shots at cost 254,510,367.77. [Portfolio projection](results.json) is 33.36308. All 15 symbolic certificates and alternate probes passed. The prediction held. No Kaggle submission.

## Status

2026-12-23 verified and packaged. Rebuilt sources matched all 18 hashes.
