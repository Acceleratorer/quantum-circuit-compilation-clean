---
id: exp-f210
title: Verify Alex Chilton oz882 Schur DQI candidate
task: dqi
status: rejected
 date: 2026-12-23
---

## Hypothesis

The `dqi_oz882.qzip` circuit published in Alex Chilton's `qcc-schur-dqi-rebuild` dataset may provide a lower-cost Q882 DQI replacement for the retained M15 circuit used in exp-f207.

## Provenance

The candidate was downloaded with Kaggle CLI from `alexchilton/qcc-schur-dqi-rebuild`, file `dqi_oz882.qzip`. The public kernel `alexchilton/33-83-lb-which-circuits-survive-private-salt` lists this archive as a source candidate but selects M15 for its final portfolio. The downloaded circuit SHA-256 is recorded in `results.json`.

## Verification

The official DQI verifier was run through `src/tools/dqi_checkpoint.py` over all 400 batches and 102,400 shots. It reported PASS for the run, but the sampled verifier found 2 value errors and 0 phase errors. Mean Toffoli count was 519,152.2138 and the official cost was 485,193,743,459.7372.

## Conclusion

Reject. The candidate is 882 qubits but has 519,157 static Toffoli-like gates and costs 59.29% more than exp-f182 M15 at 304,626,614,249.2581. It cannot improve the current portfolio. No Kaggle submission was made.

## Status

2026-12-23 verified and rejected by official cost gate.
